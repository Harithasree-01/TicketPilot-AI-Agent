# TicketPilot – AI-Powered Order Support Agent

TicketPilot is a Python-based AI order support assistant built using Google's Gemini API. The project explores how Large Language Models can interact with external functions to retrieve information and provide responses based on actual data rather than assumptions.

The idea behind TicketPilot is simple: instead of making an AI model guess an order's delivery status, allow it to identify when information is needed, call a Python function, retrieve the relevant details and respond to the customer.

**What TicketPilot does**

- Accepts natural-language questions about customer orders.
- Uses Gemini's function-calling capability to identify when an order lookup is required.
- Invokes a custom Python function, `lookup_order_status()`, to retrieve order information.
- Retrieves details including customer name, product, shipping status, delivery partner and tracking ID.
- Sends the function's output back to Gemini to generate a clear, context-aware response.
- Handles invalid or unknown order IDs without generating fabricated order information.
- Supports basic input normalization, including lowercase order IDs and extra spaces.

**How the tool-calling process works**

- A customer asks a question, such as "Where is my order A123?"
- Gemini analyses the request and decides whether to use the available order lookup function.
- The model generates a tool call with the required order ID.
- Python executes the requested function and retrieves the matching order details.
- The retrieved information is passed back to Gemini.
- Gemini uses the actual function result to generate the final response.

**Technologies used**

- Python – Core programming language and tool execution.
- Google Gemini API – Natural-language understanding and function calling.
- Google GenAI SDK – Communication between Python and Gemini.
- python-dotenv – Securely loading API credentials from environment variables.

**Testing and reliability**

- Tested successful order lookups using predefined order IDs.
- Verified that different order statuses are returned correctly.
- Tested unknown order IDs to ensure the assistant reports missing records honestly.
- Inspected the model's raw response to verify that a tool call occurs before the final answer.

**Running the project**

- Install the required dependencies using `pip install google-genai python-dotenv`.
- Create a `.env` file and configure your Gemini API key using `GEMINI_API_KEY=your_api_key_here`.
- Run the application using `python ticketpilot_agent.py`.
- Enter an order-related question when prompted.

**A note on the implementation**

TicketPilot currently uses a predefined sample order database for demonstration. It is a prototype of an AI-assisted support workflow, not a live integration with an e-commerce platform or shipping provider.

**What I learned**

Building TicketPilot helped me understand how an LLM can go beyond generating text and interact with Python functions to retrieve external information. I worked with function declarations, tool schemas, model-generated arguments, function execution and tool responses, bringing together the individual components into a complete tool-calling workflow.

Developed as part of the SkillMe AI Engineer Internship – Week 1 milestone.