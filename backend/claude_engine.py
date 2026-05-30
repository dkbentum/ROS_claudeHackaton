import anthropic
import config

_client = None

def get_client():
    global _client
    if _client is None and config.ANTHROPIC_API_KEY:
        _client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    return _client

def classify_session(room_id, duration_seconds, movements):
    client = get_client()
    
    if not client:
        return _fallback_classify(duration_seconds)

    try:
        movements_str = ", ".join(movements) if movements else "none recorded"
        
        prompt = (
            f"A presence sensor in hotel room {room_id} just ended a session.\n"
            f"Duration: {duration_seconds} seconds.\n"
            f"Movement pattern during session: {movements_str}.\n\n"
            "Based on this data, classify the occupant as one of:\n"
            "- Client: a paying hotel guest (long stay, settled movement)\n"
            "- Worker: hotel staff or maintenance (short burst, repeated visits)\n"
            "- Passer: briefly entered, not a guest or worker (very short, erratic)\n\n"
            "Reply with exactly one word: Client, Worker, or Passer."
        )

        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}]
        )

        result = response.content[0].text.strip().capitalize()
        
        if result in ["Client", "Worker", "Passer"]:
            return result
        return _fallback_classify(duration_seconds)

    except Exception as e:
        print(f"Claude AI error: {e}. Using fallback.")
        return _fallback_classify(duration_seconds)

def _fallback_classify(duration_seconds):
    """Simple rule-based classification when AI is unavailable."""
    if duration_seconds < 120:
        return "Passer"
    if duration_seconds < 1800:
        return "Worker"
    return "Client"
