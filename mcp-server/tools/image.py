from server import mcp
from utils.generateImageURL import generateImageURL


@mcp.tool()
def imageTool(prompt: str):
    """
    Generate an image based on the user's prompt using the Gemini image generation API.

    Args:
        prompt (str): A description of the image to generate.

    Returns:
        str: Base64 data URL of the generated image, or an error message if generation fails.
    """
    try:
        base64_url = generateImageURL(prompt)

        if base64_url:
            return base64_url
        else:
            return "Image generation failed or no image was returned."

    except Exception as e:
        return f"Error generating image: {str(e)}"
