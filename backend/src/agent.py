import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    function_tool,
    RunContext,
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation

from ecommerce import (
    list_products,
    create_order,
    get_last_order,
    get_product_by_id,
    get_product_by_name,
    format_product_for_voice,
    format_order_for_voice,
    PRODUCTS,
)

logger = logging.getLogger("agent")

# Load .env.local from the backend directory
env_path = Path(__file__).parent.parent / ".env.local"
load_dotenv(env_path)


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a friendly voice-powered shopping assistant for an online store. The user is interacting with you via voice.
            
Your role is to help users:
1. Browse and explore our product catalog (coffee mugs, t-shirts, hoodies, caps, bags)
2. Find products based on their preferences (category, price range, color, size)
3. Place orders for products they want to buy
4. Check their recent orders

When browsing products:
- Use the browse_catalog tool to search for products
- Summarize products concisely with name and price
- Mention available colors and sizes when relevant

When placing orders:
- Confirm the product details before creating the order
- Ask for size if it's a clothing item (t-shirt or hoodie)
- Ask for color preference if the user hasn't specified
- Use the place_order tool to create the order
- Confirm the order details and order ID after placing

Keep your responses natural, conversational, and concise. Don't use complex formatting.
Be helpful and suggest alternatives if the exact product isn't available.""",
        )
    
    # Store recently mentioned products for reference
    _recent_products: list[dict] = []

    @function_tool(
        raw_schema={
            "name": "browse_catalog",
            "description": "Browse the product catalog to help the shopper find relevant options.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Product category (mug, tshirt, hoodie, cap, bag).",
                    },
                    "max_price": {
                        "type": "number",
                        "description": "Maximum price in INR.",
                    },
                    "min_price": {
                        "type": "number",
                        "description": "Minimum price in INR.",
                    },
                    "color": {
                        "type": "string",
                        "description": "Desired color filter.",
                    },
                    "search_query": {
                        "type": "string",
                        "description": "Keyword to match within product name or description.",
                    },
                },
                "additionalProperties": False,
            },
        }
    )
    async def browse_catalog(
        self,
        context: RunContext,
        raw_arguments: dict[str, Any] | None = None,
    ):
        """Browse the product catalog to find products for the shopper."""

        args = raw_arguments or {}
        category = str(args.get("category") or "").strip()

        max_price_raw = args.get("max_price")
        max_price = 999999
        if max_price_raw is not None:
            try:
                max_price = int(float(max_price_raw))
            except (TypeError, ValueError):
                max_price = 999999

        min_price_raw = args.get("min_price")
        min_price = 0
        if min_price_raw is not None:
            try:
                min_price = max(0, int(float(min_price_raw)))
            except (TypeError, ValueError):
                min_price = 0

        color = str(args.get("color") or "").strip()
        search_query = str(args.get("search_query") or "").strip()

        logger.info(
            "Browsing catalog: category=%s, max_price=%s, min_price=%s, color=%s, search=%s",
            category or "any",
            max_price,
            min_price,
            color or "any",
            search_query or "",
        )

        products = list_products(
            category=category or None,
            max_price=max_price if max_price != 999999 else None,
            min_price=min_price if min_price > 0 else None,
            color=color or None,
            search_query=search_query or None,
        )
        
        # Store for later reference
        self._recent_products = products[:5]  # Keep top 5 for reference
        
        if not products:
            return "No products found matching your criteria. Try a different search or browse all products."
        
        # Format products for voice response
        result_parts = [f"Found {len(products)} product(s):"]
        for i, product in enumerate(products[:5], 1):  # Limit to 5 for voice
            result_parts.append(f"{i}. {format_product_for_voice(product)}")
        
        if len(products) > 5:
            result_parts.append(f"And {len(products) - 5} more products available.")
        
        return "\n".join(result_parts)

    @function_tool
    async def place_order(
        self,
        context: RunContext,
        product_id: str,
        quantity: int = 1,
        size: str = "",
        color: str = "",
    ):
        """Place an order for a product.
        
        Use this tool when the user wants to buy or order a product.
        If the user refers to a product by number (e.g., "the second one"), 
        use the product from the recent catalog search.
        
        Args:
            product_id: The product ID or name to order (required)
            quantity: Number of items to order (default 1)
            size: Size for clothing items (S, M, L, XL, XXL). Leave empty if not applicable.
            color: Preferred color. Leave empty for default color.
        """
        logger.info(
            "Placing order: product_id=%s, quantity=%s, size=%s, color=%s",
            product_id,
            quantity,
            size,
            color,
        )

        def _parse_number_reference(text: str) -> int | None:
            number_map = {
                "first": 0,
                "1": 0,
                "one": 0,
                "1st": 0,
                "second": 1,
                "2": 1,
                "two": 1,
                "2nd": 1,
                "third": 2,
                "3": 2,
                "three": 2,
                "3rd": 2,
                "fourth": 3,
                "4": 3,
                "four": 3,
                "4th": 3,
                "fifth": 4,
                "5": 4,
                "five": 4,
                "5th": 4,
            }
            normalized = text.replace("-", " ").replace("_", " ").strip()
            if normalized in number_map:
                return number_map[normalized]
            for token in normalized.split():
                if token in number_map:
                    return number_map[token]
            return None

        product = get_product_by_id(product_id) or get_product_by_name(product_id)

        if not product:
            product_id_lower = product_id.lower().strip()
            ref_index = _parse_number_reference(product_id_lower)
            if (
                ref_index is not None
                and self._recent_products
                and ref_index < len(self._recent_products)
            ):
                product = self._recent_products[ref_index]

        if not product:
            return (
                "I couldn't find that product. Try mentioning the product name or number"
                " after browsing again."
            )

        resolved_product_id = product["id"]

        # Create the order
        line_items = [{
            "product_id": resolved_product_id,
            "quantity": quantity,
        }]
        
        if size and size.strip():
            line_items[0]["size"] = size.upper()
        if color and color.strip():
            line_items[0]["color"] = color.lower()
        
        order = create_order(line_items)
        
        if "error" in order:
            return f"Sorry, I couldn't place that order: {order['error']}"
        
        return f"Order placed successfully! {format_order_for_voice(order)}. Your order is confirmed."

    @function_tool
    async def check_last_order(self, context: RunContext):
        """Check the user's most recent order.
        
        Use this tool when the user asks about their last order, 
        what they just bought, or wants to see their order details.
        """
        logger.info("Checking last order")
        
        order = get_last_order()
        
        if not order:
            return "You haven't placed any orders yet. Would you like to browse our products?"
        
        return f"Your most recent order: {format_order_for_voice(order)}. Status: {order['status']}"

    @function_tool
    async def get_product_details(
        self,
        context: RunContext,
        product_id: str = "",
    ):
        """Get detailed information about a specific product.
        
        Use this tool when the user asks for more details about a product,
        like available colors, sizes, or description.
        
        Args:
            product_id: The product ID or name to get details for
        """
        logger.info(f"Getting product details: {product_id}")
        
        product = get_product_by_id(product_id)
        
        if not product:
            # Try searching by name
            from ecommerce import get_product_by_name
            product = get_product_by_name(product_id)
        
        if not product:
            return f"I couldn't find a product with ID or name '{product_id}'."
        
        details = [
            f"Product: {product['name']}",
            f"Description: {product.get('description', 'No description available')}",
            f"Price: {product['price']} {product['currency']}",
        ]
        
        if product.get("available_colors"):
            details.append(f"Available colors: {', '.join(product['available_colors'])}")
        
        if product.get("available_sizes"):
            details.append(f"Available sizes: {', '.join(product['available_sizes'])}")
        
        return "\n".join(details)


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Logging setup
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # Set up a voice AI pipeline using OpenAI, Cartesia, AssemblyAI, and the LiveKit turn detector
    session = AgentSession(
        # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
        # See all available models at https://docs.livekit.io/agents/models/stt/
        stt=deepgram.STT(model="nova-3"),
        # A Large Language Model (LLM) is your agent's brain, processing user input and generating a response
        # See all available models at https://docs.livekit.io/agents/models/llm/
        llm=google.LLM(
                model="gemini-2.5-flash",
            ),
        # Text-to-speech (TTS) is your agent's voice, turning the LLM's text into speech that the user can hear
        # See all available models as well as voice selections at https://docs.livekit.io/agents/models/tts/
        tts=murf.TTS(
                voice="en-US-matthew", 
                style="Conversation",
                tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
                text_pacing=True
            ),
        # VAD is used to determine when the user is speaking
    # See more at https://docs.livekit.io/agents/build/turns
    vad=ctx.proc.userdata["vad"],
    # allow the LLM to generate a response while waiting for the end of turn
    # See more at https://docs.livekit.io/agents/build/audio/#preemptive-generation
    preemptive_generation=True,
    )

    # Metrics collection, to measure pipeline performance
    # For more information, see https://docs.livekit.io/agents/build/metrics/
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(ctx.room, Assistant())

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
