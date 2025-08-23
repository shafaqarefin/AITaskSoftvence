from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import base64

# Your Gemini API key
geminiAPI = 'AIzaSyDEUjguUvHog-gbV-mAIedE1v8pEpCTpBQ'


def generateImageURL(query: str):
    try:
        client = genai.Client(api_key=geminiAPI)
        contents = query

        response = client.models.generate_content(
            model="gemini-2.0-flash-preview-image-generation",
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=['TEXT', 'IMAGE']
            )
        )

        # Check if there are any candidates
        if not response.candidates or len(response.candidates) == 0:
            print("No candidates returned by Gemini API.")
            return None

        base64_image = None

        for part in response.candidates[0].content.parts:
            if part.text:
                print("Text output:", part.text)
            elif part.inline_data:
                # Convert raw image bytes to PIL Image
                image = Image.open(BytesIO(part.inline_data.data))
                image.save('gemini-native-image.png')
                image.show()

                # Convert to base64 for URL
                b64_str = base64.b64encode(
                    part.inline_data.data).decode("utf-8")
                base64_image = f"data:image/png;base64,{b64_str}"

        if base64_image:
            print("Base64 Image URL generated successfully.")
        else:
            print("No image data found in the response.")

        return base64_image

    except Exception as e:
        print("Error while generating image:", str(e))
        return None
