from langgraph.graph import StateGraph, START, END
from typing import TypedDict, List, Optional, Dict, Annotated, Tuple, Any
from langchain_core.messages import AnyMessage
from agents.risk_match_agent import classify_rfp_text
from agents.neo4j_query_agent import fetch_related_graph
from agents.graph_visualizer import generate_csv_file_three,  gene_html_three
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    similarity_search_content: List[str]
    query_result: Optional[List]
    ai_generated_result: str
    graph_result: Optional[Dict[Any, Any]]
    matches: Optional[Tuple[Any, Any]]
    project_ids: Optional[Tuple[str]]
    risk_ids_relations: Optional[List[Dict[Any, Any]]]
    result_dir: str
    csv_result_path: str
    sub_csv_file: Optional[Tuple[Any, Any]]


def generate_similarity_search_content(state: AgentState):
    """This will use to generate similarity search content."""
    current_message = state.get("messages", None)
    if not current_message:
        raise ValueError("There is no RFP content provided.")
    rfp_text_matches, project_ids = classify_rfp_text(current_message[-1].content)
    return {"matches": rfp_text_matches,
            "project_ids": project_ids}


def pull_graph_details(state: AgentState):
    """This will use to pull the graph db details to get relationship with other nodes."""
    project_ids = state.get("project_ids", None)
    if not project_ids:
        raise ValueError("There is no project ID's identified from graph DB. Please change your query.")
    risk_ids_relations = fetch_related_graph(project_ids)
    return {"risk_ids_relations": risk_ids_relations}


def generate_graph_visualization(state: AgentState):
    """This will use to build the graphdb data for visualization."""
    risk_ids_relations = state.get("risk_ids_relations", None)
    if not risk_ids_relations:
        raise ValueError("There is no Risk ID relationship identified from graph DB. Please change your query.")
    # result_dir = generate_image_using_plotly(risk_ids_relations)
    # result_dir = generate_html_based_plotly_chart(risk_ids_relations)
    # result_dir = generate_html_many_to_many_plotly_chart(risk_ids_relations)
    # result_dir = generate_html_chart_with_multi_node_connect(risk_ids_relations)
    result_dir, csv_result_path,p1,p2,p3 = gene_html_three(risk_ids_relations)
    # result_dir = gene_html_one(risk_ids_relations)
    # csv_result_path = generate_csv_file(risk_ids_relations)
    # csv_result_path = generate_csv_two_file(risk_ids_relations)
    # csv_result_path = generate_csv_file_three(risk_ids_relations)
    return {"result_dir": result_dir,
            "csv_result_path": csv_result_path,
            "sub_csv_file":(p1,p2,p3)}


def build_graph():
    builder = StateGraph(AgentState)
    builder.add_node("similar_search_agent", generate_similarity_search_content)
    builder.add_node("pull_graph_details_agent", pull_graph_details)
    builder.add_node("generate_graph_visualization_agent", generate_graph_visualization)
    builder.add_edge(START, "similar_search_agent")
    builder.add_edge("similar_search_agent", "pull_graph_details_agent")
    builder.add_edge("pull_graph_details_agent", "generate_graph_visualization_agent")
    builder.add_edge("generate_graph_visualization_agent", END)
    return builder.compile()


# graph = build_graph()
#
rfp_text = "This Request for Proposal (RFP) outlines the requirements for the 'Tasmania Lucas Creek Dam Project' " \
           "project, which is a critical infrastructure initiative located in the Tasmania region of Australia. The " \
           "initiative involves the development of a new water storage dam near Lucas Creek aiming to bolster " \
           "regional water security and support agricultural growth in Tasmania. The project aims to significantly " \
           "enhance public services, stimulate economic growth, and improve environmental sustainability. The " \
           "estimated project budget is approximately AUD 1,104,000,000 over a 4-year construction and implementation " \
           "timeline. Key objectives include: Deserunt repudiandae repellat aliquid temporibus aperiam animi illo " \
           "sapiente quae neque.. Proponents are expected to provide innovative solutions for design, construction, " \
           "environmental management, and stakeholder engagement. The RFP details the need for advanced engineering, " \
           "robust project management capabilities, and a strong commitment to local content and employment. The " \
           "successful proponent will demonstrate a track record in delivering complex infrastructure projects, " \
           "adherence to Australian regulatory standards, and a comprehensive understanding of the challenges and " \
           "opportunities inherent in major public-private partnerships. Specific attention is required for risk " \
           "management, technological integration, and long-term operational sustainability. This summary covers the " \
           "essence of the full 1000-word RFP document, which provides in-depth specifications and requirements."
graph = build_graph()
state = {"messages": rfp_text}
final_output = graph.invoke(state)

print("final result:", final_output)