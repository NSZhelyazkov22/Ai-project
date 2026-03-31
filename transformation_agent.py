import os
from dotenv import load_dotenv
import weaviate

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
        headers={"X-OpenAI-Api-Key": os.getenv("OPENAI_API_KEY")}
    )


def run_transformation_workflow(collection_name="Movies", property_name="summary"):
    client = connect_client()

    try:
        from weaviate.agents.transformation import TransformationAgent
    except ImportError:
        raise ImportError("weaviate.agents.transformation not available in this weaviate-client version")

    transformation_agent = TransformationAgent(client=client, collection=collection_name)

    instruction = (
        "Create a short summary of each movie from the description field, "
        "max 20 words, written in Bulgarian."
    )

    workflow_id = transformation_agent.transform(
        property_name=property_name,
        description=instruction,
        target_properties=["description"],
        dry_run=False,
    )

    return workflow_id


def get_workflow_status(workflow_id):
    client = connect_client()

    try:
        from weaviate.agents.transformation import TransformationAgent
    except ImportError:
        raise ImportError("weaviate.agents.transformation not available in this weaviate-client version")

    transformation_agent = TransformationAgent(client=client)
    status = transformation_agent.get_workflow(workflow_id)
    return status


if __name__ == "__main__":
    workflow_id = run_transformation_workflow()
    print(f"Started transformation workflow: {workflow_id}")
    status = get_workflow_status(workflow_id)
    print("Workflow status:", status)
