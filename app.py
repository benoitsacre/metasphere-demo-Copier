from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

# Allow running with `streamlit run src/metasphere/app.py` from project root.
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from metasphere.domain import Project
from metasphere.engine import (
    add_element, add_relation, bootstrap_core, create_model, find_element,
    get_model, instantiate, validate_project,
)
from metasphere.repository import JsonProjectRepository

st.set_page_config(page_title="MetaSphere", page_icon="◉", layout="wide")
st.title("◉ MetaSphere")
st.caption("Universal modeling • Recursive metamodeling • Démonstrateur cloud 0.2")
st.info("Démonstrateur expérimental : les modifications vivent dans la session active. Exportez régulièrement votre projet en JSON ; le stockage cloud permanent et multi-utilisateur n’est pas encore activé.", icon="ℹ️")

repo = JsonProjectRepository(ROOT / "data")


def fresh_project() -> Project:
    project = Project()
    model = create_model(project, "Noyau universel", "M3")
    bootstrap_core(project, model)
    create_model(project, "Modèle de démonstration", "M1", model.id)
    return project


if "project" not in st.session_state:
    demo_path = ROOT / "data" / "demo_project.json"
    if demo_path.exists():
        st.session_state.project = repo.load(demo_path)
    else:
        st.session_state.project = fresh_project()

project: Project = st.session_state.project

with st.sidebar:
    st.header("Espace de travail")
    st.write(f"**Projet :** {project.name}")
    st.write(f"**Modèles :** {len(project.models)}")
    if st.button("Nouveau projet", use_container_width=True):
        st.session_state.project = fresh_project()
        st.rerun()
    st.divider()
    st.caption("Astuce : utilisez « Exporter JSON » pour conserver votre travail et « Importer » pour le reprendre plus tard.")
    st.download_button(
        "Exporter JSON",
        data=project.model_dump_json(indent=2),
        file_name=f"{project.id}.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded = st.file_uploader("Importer un projet JSON", type=["json"])
    if uploaded is not None and st.button("Importer"):
        try:
            st.session_state.project = Project.model_validate(json.loads(uploaded.getvalue()))
            st.rerun()
        except Exception as exc:
            st.error(f"Import impossible : {exc}")

tab_overview, tab_models, tab_elements, tab_relations, tab_validation = st.tabs(
    ["Vue d'ensemble", "Modèles", "Éléments & types", "Relations", "Validation"]
)

with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Modèles", len(project.models))
    c2.metric("Éléments", sum(len(m.elements) for m in project.models))
    c3.metric("Relations", sum(len(m.relations) for m in project.models))
    c4.metric("Niveaux distincts", len({m.level for m in project.models}))
    st.subheader("Graphe du projet")
    import networkx as nx
    graph = nx.DiGraph()
    labels = {}
    for model in project.models:
        for el in model.elements:
            graph.add_node(el.id)
            labels[el.id] = f"{el.name}\\n[{model.level}]"
            if el.type_id and find_element(project, el.type_id):
                graph.add_edge(el.type_id, el.id, label="instanceOf")
        for rel in model.relations:
            graph.add_edge(rel.source_id, rel.target_id, label=rel.relation_type)
    if graph.number_of_nodes():
        st.graphviz_chart("digraph MetaSphere { rankdir=LR; node [shape=box, style=rounded]; " +
                          " ".join(f'"{n}" [label="{labels.get(n,n).replace(chr(34), chr(39))}"];'
                                   for n in graph.nodes) +
                          " " + " ".join(f'"{a}" -> "{b}" [label="{d.get("label","")}"];'
                                         for a, b, d in graph.edges(data=True)) + " }",
                          use_container_width=True)
    else:
        st.info("Le projet ne contient pas encore d'éléments.")

with tab_models:
    st.subheader("Modèles disponibles")
    for model in project.models:
        with st.expander(f"{model.name} — {model.level} ({len(model.elements)} éléments)"):
            st.write(f"Identifiant : `{model.id}`")
            st.write(f"Conforme à : `{model.conforms_to_model_id or '—'}`")
            st.write(model.description or "Aucune description.")
    st.divider()
    st.subheader("Créer un modèle")
    with st.form("new_model"):
        model_name = st.text_input("Nom du modèle")
        model_level = st.text_input("Niveau d'abstraction", value="M1",
                                    help="Étiquette libre : M4, métier, physique, etc.")
        conform_options = {"Aucun": None}
        conform_options.update({f"{m.name} ({m.level})": m.id for m in project.models})
        conform_choice = st.selectbox("Conforme à", list(conform_options))
        submitted = st.form_submit_button("Créer le modèle")
        if submitted:
            if not model_name.strip():
                st.error("Le nom est obligatoire.")
            else:
                create_model(project, model_name.strip(), model_level.strip() or "M1",
                             conform_options[conform_choice])
                st.success("Modèle créé.")
                st.rerun()

with tab_elements:
    st.subheader("Éléments et types")
    model_options = {f"{m.name} ({m.level})": m.id for m in project.models}
    if not model_options:
        st.info("Créez d'abord un modèle.")
    else:
        selected_model_label = st.selectbox("Modèle cible", list(model_options), key="element_model")
        target_model_id = model_options[selected_model_label]
        target_model = get_model(project, target_model_id)
        elements = [e for m in project.models for e in m.elements]
        type_options = {"Aucun type": None}
        type_options.update({f"{e.name} — {e.id[:8]}": e.id for e in elements})
        with st.form("new_element"):
            name = st.text_input("Nom de l'élément")
            type_label = st.selectbox("Type (facultatif)", list(type_options))
            level = st.text_input("Niveau", value=target_model.level)
            description = st.text_area("Description")
            provisional = st.checkbox("Élément provisoire")
            submitted = st.form_submit_button("Ajouter l'élément")
            if submitted:
                if not name.strip():
                    st.error("Le nom est obligatoire.")
                else:
                    add_element(project, target_model_id, name.strip(),
                                type_options[type_label], level.strip() or target_model.level,
                                provisional=provisional, description=description)
                    st.success("Élément ajouté.")
                    st.rerun()
        st.divider()
        rows = []
        for m in project.models:
            for e in m.elements:
                typed = find_element(project, e.type_id).name if e.type_id and find_element(project, e.type_id) else "—"
                rows.append({"Nom": e.name, "Type": typed, "Modèle": m.name,
                             "Niveau": e.level, "Provisoire": e.provisional, "ID": e.id})
        st.dataframe(rows, use_container_width=True, hide_index=True)

with tab_relations:
    st.subheader("Créer une relation")
    all_elements = [e for m in project.models for e in m.elements]
    if len(all_elements) < 2:
        st.info("Il faut au moins deux éléments.")
    else:
        element_options = {f"{e.name} — {e.id[:8]}": e.id for e in all_elements}
        with st.form("new_relation"):
            relation_model = st.selectbox("Modèle qui porte la relation", list(model_options),
                                          key="relation_model")
            relation_name = st.text_input("Nom de la relation")
            source = st.selectbox("Source", list(element_options))
            target = st.selectbox("Cible", list(element_options))
            relation_type = st.selectbox("Nature", [
                "relatedTo", "composedOf", "specializes", "dependsOn",
                "references", "transformsInto", "interactsWith", "causes"
            ])
            submitted = st.form_submit_button("Créer la relation")
            if submitted:
                if not relation_name.strip():
                    st.error("Le nom est obligatoire.")
                elif element_options[source] == element_options[target] and relation_type == "specializes":
                    st.error("Une spécialisation réflexive est probablement une erreur.")
                else:
                    add_relation(project, model_options[relation_model], relation_name.strip(),
                                 element_options[source], element_options[target], relation_type)
                    st.success("Relation créée.")
                    st.rerun()
    for m in project.models:
        if m.relations:
            st.markdown(f"**{m.name}**")
            st.dataframe([{"Relation": r.name, "Type": r.relation_type,
                           "Source": find_element(project, r.source_id).name if find_element(project, r.source_id) else r.source_id,
                           "Cible": find_element(project, r.target_id).name if find_element(project, r.target_id) else r.target_id}
                          for r in m.relations], use_container_width=True, hide_index=True)

with tab_validation:
    st.subheader("Contrôle de cohérence")
    issues = validate_project(project)
    errors = [i for i in issues if i["severity"] == "error"]
    warnings = [i for i in issues if i["severity"] == "warning"]
    a, b, c = st.columns(3)
    a.metric("Erreurs", len(errors))
    b.metric("Avertissements", len(warnings))
    c.metric("Statut", "Valide" if not errors else "À corriger")
    if not issues:
        st.success("Aucun problème détecté par les règles de validation actuelles.")
    for issue in issues:
        if issue["severity"] == "error":
            st.error(issue["message"])
        else:
            st.warning(issue["message"])

st.caption("MetaSphere Demo 0.2 — prototype expérimental. Le moteur métier est indépendant de Streamlit.")
