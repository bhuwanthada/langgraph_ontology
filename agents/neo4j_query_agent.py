from neo4j import GraphDatabase
from dotenv import load_dotenv
import os
from collections import defaultdict
import json
load_dotenv()


NEO4J_URI=os.getenv("NEO4J_URI", None)
NEO4J_USERNAME=os.getenv("NEO4J_USERNAME", None)
NEO4J_PASSWORD=os.getenv("NEO4J_PASSWORD", None)
NEO4J_DATABASE=os.getenv("NEO4J_DATABASE", None)
AURA_INSTANCEID=os.getenv("NEO4J_PASSWORD_inst02", None)
AURA_INSTANCENAME=os.getenv("AURA_INSTANCENAME", None)


driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
driver.verify_connectivity()
print("Connection to Neo4j AuraDB established successfully!")


def query_risks(categories, level1s, level2s):
    with driver.session() as session:
        query = """
        MATCH (r:RiskOpportunity)-[:BELONGS_TO]->(c:Category),
              (r)-[:LEVEL1]->(l1:Level1Category),
              (r)-[:LEVEL2]->(l2:Level2Category)
        WHERE c.name IN $cat AND l1.name IN $lvl1 AND l2.name IN $lvl2
        RETURN r.description AS Risk, r.consequence AS Consequence, r.mitigation AS Mitigation
        LIMIT 10
        """
        result = session.run(query, cat=categories, lvl1=level1s, lvl2=level2s)
        return [dict(record) for record in result]


def organize_by_risk_safe(raw_data):
    # Step 1: Group by risk_id and accumulate relationship paths
    grouped = defaultdict(lambda: {
        'risk_id': '',
        'project': '',
        'label': '',
        'type': '',
        'relationship_path': []
    })

    for item in raw_data:
        source = item['source_node']
        rid = source['id']
        group = grouped[rid]

        group['risk_id'] = rid
        group['project'] = source['project']
        group['label'] = source['label']
        group['type'] = source['type']

        for rel in item['relationship_path']:
            # Check if this relationship is already added
            if rel not in group['relationship_path']:
                group['relationship_path'].append(rel)

    # Step 2: Convert to final list format
    return list(grouped.values())


def process_data(input_data):
    grouped = defaultdict(lambda: {
        'p_id': '',
        'project': '',
        'label': '',
        'relationship_path': []
    })
    for entry in input_data:
        source = entry['source_node']
        p_id = source['p_id']

        if not grouped[p_id]['p_id']:
            grouped[p_id]['p_id'] = p_id
            grouped[p_id]['project'] = source['project']
            grouped[p_id]['label'] = source['label']

        prev_label = source['label']
        for rel in entry['relationship_path']:
            grouped[p_id]['relationship_path'].append({
                'parent_node': prev_label,
                'target_node': rel['target']['label'],
                'relationship': rel['relationship'],
                'value': rel['target']['name'],
                'target': rel['target']
            })
            prev_label = rel['target']['label']

    output_data = list(grouped.values())
    return output_data


def fetch_related_graph(p_ids):
    with driver.session() as session:
        results = session.run(
        """
        UNWIND $ids AS rfp_ids
        MATCH (r:ProjectRFP {p_id: rfp_ids})
        OPTIONAL MATCH (r)-[rel1:BELONGS_TO_CATEGORY]->(cat:Category)
        OPTIONAL MATCH (cat)-[rel2:DESCRIBE_NATURE_OF_RISK_OR_OPPRTUNITY]->(rbs:RBSCategoryDescription)
        RETURN 
          {
            label: labels(r)[0],
            id: r.id,
            p_id: r.p_id,
            project: r.project,
            RFPDetail: r.RFPDetail
          } AS source_node,
          [
            CASE WHEN rel1 IS NOT NULL THEN {
              relationship: type(rel1),
              target: {
                label: labels(cat)[0],
                name: cat.name,
                c_id: cat.c_id,
                lor: cat.lor,
                l1_cat: cat.l1_cat,
                l2_cat: cat.l2_cat
              }
            } END,
            CASE WHEN rel2 IS NOT NULL THEN {
              relationship: type(rel2),
              target: {
                label: labels(rbs)[0],
                desc_id: rbs.desc_id,
                desc: rbs.desc,
                risk_or_opportunity: rbs.risk_or_opportunity,
                name: rbs.risk_or_opportunity                
              }
            } END
          ] AS relationship_path
  """
            , ids=p_ids)
        list_result = [dict(record) for record in results]
        for element in list_result:
            connected_node = element.get("relationship_type", None)
            if connected_node == "HAS_EMBEDDING":
                element["target_node"]["name"]=["embed_vector"]
        process_risk_ids = []
        new_data_to_process = []
        for idx, element in enumerate(list_result):
            if element["source_node"]["p_id"] not in process_risk_ids:
                process_risk_ids.append(element["source_node"]["p_id"])
                # new_data_to_process.extend(list_result[idx])
                new_data_to_process.extend(list_result[idx:idx+500])
        organized_graph_data = process_data(new_data_to_process)
        return organized_graph_data