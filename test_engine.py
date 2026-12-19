from metasphere.domain import Project
from metasphere.engine import (
    add_element, add_relation, bootstrap_core, create_model, instantiate, validate_project
)


def make_project():
    p = Project()
    m = create_model(p, "Core", "M3")
    bootstrap_core(p, m)
    return p, m


def test_core_bootstrap_creates_primitives():
    p, m = make_project()
    names = {e.name for e in m.elements}
    assert {"Node", "Type", "Relation", "Property", "Constraint", "Model", "View", "Transformation"} <= names


def test_recursive_typing_and_instantiation():
    p, core = make_project()
    type_element = next(e for e in core.elements if e.name == "Type")
    domain = create_model(p, "Domain", "M2", core.id)
    person_type = add_element(p, domain.id, "Person", type_id=type_element.id)
    instance_model = create_model(p, "Instances", "M1", domain.id)
    person = instantiate(p, instance_model.id, person_type.id, "Alice")
    assert person.type_id == person_type.id
    assert validate_project(p) == []


def test_relation_endpoints_must_exist():
    p, core = make_project()
    a = add_element(p, core.id, "A")
    b = add_element(p, core.id, "B")
    rel = add_relation(p, core.id, "A relates to B", a.id, b.id)
    assert rel.source_id == a.id
    assert validate_project(p) == []


def test_unknown_type_is_rejected():
    import pytest
    from metasphere.engine import MetaSphereError
    p, _ = make_project()
    m = create_model(p, "M")
    with pytest.raises(MetaSphereError):
        add_element(p, m.id, "Broken", type_id="missing")
