import os
from dotenv import load_dotenv
import weaviate
from weaviate.agents.query import QueryAgent

load_dotenv()


def check_env_vars():
    missing = [name for name in ["WEAVIATE_URL", "WEAVIATE_API_KEY", "OPENAI_API_KEY"] if not os.getenv(name)]
    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Please set them in .env or environment."
        )


def connect_client():
    check_env_vars()
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=weaviate.auth.AuthApiKey(os.getenv("WEAVIATE_API_KEY")),
        headers={
            "X-OpenAI-Api-Key": os.getenv("OPENAI_API_KEY")
        }
    )


def create_agent():
    client = connect_client()

    agent = QueryAgent(
        client=client,
        collections=["Movies", "Actors"],
        system_prompt="""
You are a helpful movie assistant.

- Answer user questions based on the Movies and Actors collections.
- Use quotes from the data when possible.
- If data is missing, say "I don't know".
- Keep answers short, clear, and avoid hallucinations.
"""
    )

    return agent


def ask_agent(agent, user_input, conversation_history=None):
    try:
        query_kwargs = {}
        if conversation_history:
            query_kwargs["conversation_state"] = conversation_history

        result = agent.query(user_input, **query_kwargs)

        if isinstance(result, dict):
            return result.get("answer", str(result))

        return str(result)

    except Exception as e:
        return f"❌ Error querying agent: {type(e).__name__}: {str(e)}"