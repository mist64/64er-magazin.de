"""The no-source check's verdict: the plant is the red, a natural instance is not required but is asserted when present."""
from r005_no_source_verdict import verdict

PLANTS_OK = {600: (0.0, 251.469), 2400: (0.0, 251.469)}


def test_a_healthy_issue_with_no_natural_instance_passes_and_says_so_plainly():
    bad, lines = verdict(0.0, PLANTS_OK, 2.0, "max |skew| 0.54 deg; full-bleed pages square")
    assert bad == []
    assert "NO PAGE OF THIS ISSUE'S SAMPLE EXERCISES THE INVARIANT" in lines[0] and "not NEEDED" in lines[0]
    assert "max |skew| 0.54 deg" in lines[0]


def test_a_natural_instance_is_reported_as_one_not_as_absence():
    bad, lines = verdict(20.79, PLANTS_OK, 2.0)
    assert bad == [] and "NATURAL INSTANCE" in lines[0] and "NO PAGE" not in lines[0]


def test_a_plant_that_does_not_land_is_red():
    bad, _ = verdict(0.0, {600: (0.0, 0.5), 2400: (0.0, 251.0)}, 2.0)
    assert len(bad) == 1 and "600 dpi" in bad[0] and "did not land" in bad[0]


def test_a_plant_that_survives_the_invariant_is_red():
    bad, _ = verdict(0.0, {2400: (3.2, 251.0)}, 2.0)
    assert len(bad) == 1 and "survive the invariant" in bad[0]


def test_no_plant_at_all_is_red_a_check_needs_its_controlled_instance():
    bad, _ = verdict(0.0, {}, 2.0)
    assert len(bad) == 1 and "no plant ran" in bad[0]


def test_health_cannot_fail_the_check_but_a_missing_resolution_plant_can():
    assert verdict(0.0, PLANTS_OK, 2.0)[0] == []                      # the old rule failed exactly this
    assert verdict(0.0, {2400: (0.0, 251.0)}, 2.0)[0] == []           # one resolution present in the sample: one plant
