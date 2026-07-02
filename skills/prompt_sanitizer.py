"""
Utility module for sanitizing and stripping potential security threat signatures from prompts.
"""
import html

def sanitize_prompt(prompt: str) -> str:
    """
    Applies standard sanitization rules to the input prompt, such as escaping HTML,
    stripping non-printable control characters, and cleaning white space.

    Args:
        prompt (str): The raw user prompt.

    Returns:
        str: The sanitized prompt.
    """
    if not prompt:
        return ""
        
    # Strip leading/trailing whitespaces
    sanitized = prompt.strip()
    
    # Escape HTML tags to prevent execution/injection in UI/markdown reports
    sanitized = html.escape(sanitized)
    
    # Filter out non-printable control characters (except common formatting characters)
    sanitized = "".join(ch for ch in sanitized if ch.isprintable() or ch in ('\n', '\r', '\t'))
    
    return sanitized
