from server import mcp


@mcp.tool()
def generateContent():
    """
     Generate social mean content tailored to the online platform given.Include emojis,tags wherever apprpriate.

     Args:
         query (str): The question or topic the user wants information about.

     Returns:
         str: A appropriate platform specific tailored content.
     """
