### Cypher query
def query_neo4j(driver, query, parameters=None):
    """Using configued neo4j driver with query and parameter. Return record from neo4j database."""
    with driver.session() as session:
        result = session.run(query, parameters or {})
        return [record for record in result]
    
### for a selected event and its prob, find all nodes and probagating prob with relationship "impact"
def propagate_probability(driver, event, prob):
    propagated_probs = {}
    def traverse(event, prob):
        with driver.session() as session:
            query = """
            MATCH (e1 {name: $event})-[r:impact]->(e2)
            RETURN e2.name AS affected_event, r.probability AS impact_prob
            """
            result = session.run(query, event=event)

            for record in result:
                affected_event = record["affected_event"]
                impact_prob = record["impact_prob"]  # Probability from relationship

                # Calculate propagated probability
                new_prob = prob * impact_prob  

                # Store the probability
                if affected_event in propagated_probs:
                    propagated_probs[affected_event] += new_prob  # Combine probabilities if multiple paths exist
                else:
                    propagated_probs[affected_event] = new_prob

                # Continue downstream
                traverse(affected_event, new_prob)

    # Start traversal from the disruption event
    traverse(event, prob)

    return propagated_probs # contain a dictionary of node and prob

### for an impacted node, find all contigency solutions and sort them in decending sequence based on the probability
def find_solutions_for_node(driver, node_a, prob_a):
    """
    Finds all solution nodes linked to `node_a`, calculates conditional probabilities.
    Returns a list of tuples (solution_node, probability).
    """
    solution_probs = []
    
    with driver.session() as session:
        query = """
        MATCH (a {name: $node_a})-[r]->(b)
        RETURN b.name AS solution_node, r.probability AS link_prob
        """
        result = session.run(query, node_a=node_a)

        for record in result:
            solution_node = record["solution_node"]
            link_prob = record["link_prob"]  # Probability from link a -> b
            
            # Calculate conditional probability
            prob_b = prob_a * link_prob
            
            # Store result
            solution_probs.append((solution_node, prob_b))
            
        # Sort solutions in descending order based on probability
        solution_probs.sort(key=lambda x: x[1], reverse=True)

    return solution_probs

### for a list of impact_nodes, find all contigency soltuions with prob and sort it from decensding order
def find_all_solutions(driver, impact_nodes):
    """
    Finds solution nodes for all nodes in propagated_probabilities.
    Returns a dictionary {node_a: [(solution_node, probability), ...]}
    """
    all_solutions = {}

    for node_a, prob_a in impact_nodes.items():
        solutions = find_solutions_for_node(driver, node_a, prob_a)
        all_solutions[node_a] = solutions  # Store solutions for this node

    return all_solutions

### Find node_type of a given node_name in the graph
def get_node_types(driver, node_name):
    """
    Given a name of a node, returns the node_type.
    """
    with driver.session() as session:
        query = """
        MATCH (n {name: $name})
        RETURN n.type AS type
        """
        result = session.run(query, name=node_name)
        node_type = result.single()
            
    return node_type["type"] if node_type else "Unknown"