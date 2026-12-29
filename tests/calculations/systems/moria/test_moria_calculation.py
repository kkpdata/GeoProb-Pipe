

def test_calculation():

    ##
    from probabilistic_library import Alpha
    from geoprob_pipe.calculations.systems.base_objects.system_calculation import SystemCalculation
    from geoprob_pipe.calculations.systems.moria.reliability_calculation import  (
        MORIACalculation)
    from geoprob_pipe.calculations.systems.moria.initial_input import (
        INITIAL_INPUT)

    obj: SystemCalculation = MORIACalculation(distributions=INITIAL_INPUT)

    # Run prob system
    obj.run()
    assert obj.validation_messages.cnt == 0

    # Model resultaten
    print(f"\nModellen:")
    for design_point in obj.results.dps_limit_states:
        print(f"{design_point.identifier=}")
        print(f"  {design_point.is_converged=}")
        print(f"  {design_point.reliability_index=}")
        for alpha in design_point.alphas:
            alpha: Alpha
            print(f"  {alpha.variable.name=}, {alpha.alpha=}, {alpha.alpha*alpha.alpha=}")
        alphas_values = [alpha.alpha for alpha in design_point.alphas]
        invloedsfactoren = [value * value for value in alphas_values]
        sum_invloedsfactoren = round(sum(invloedsfactoren), 2)
        assert sum_invloedsfactoren == 1.00, \
            f"De som van de invloedsfactoren ({sum_invloedsfactoren=}) is niet gelijk aan aan 1.00."

    # Systeem resultaten
    print(f"\nSysteem:")
    beta = obj.results.dp_combine.reliability_index
    print(f"  {beta=}")
    for alpha in obj.results.dp_combine.alphas:
        alpha: Alpha
        print(f"  {alpha.variable.name=}, {alpha.alpha=}, {alpha.alpha*alpha.alpha=}")
    alphas_values = [alpha.alpha for alpha in obj.results.dp_combine.alphas]
    invloedsfactoren = [value * value for value in alphas_values]
    sum_invloedsfactoren = round(sum(invloedsfactoren), 2)
    assert sum_invloedsfactoren == 1.00, \
        f"De som van de invloedsfactoren ({sum_invloedsfactoren=}) is niet gelijk aan aan 1.00."

    ##


def test_calculation_matches_crude_monte_carlo():
    from math import isclose

    from probabilistic_library import ReliabilityMethod
    from geoprob_pipe.calculations.systems.moria.initial_input import (
        INITIAL_INPUT)
    from geoprob_pipe.calculations.systems.moria.reliability_calculation import (
        MORIACalculation)

    form = MORIACalculation(distributions=INITIAL_INPUT)
    form.run()

    monte_carlo = MORIACalculation(
        distributions=INITIAL_INPUT,
        reliability_settings={
            "reliability_method": ReliabilityMethod.crude_monte_carlo.__str__(),
            "maximum_samples": 100_000,
            "is_repeatable_random": True,
            "random_seed": 12345,
            "reuse_calculations": False,
            "save_convergence": True,
        },
    )
    monte_carlo.run()

    assert form.validation_messages.cnt == 0
    assert monte_carlo.validation_messages.cnt == 0

    design_points_form = form.results.dps_limit_states + [form.results.dp_combine]
    monte_carlo_design_points = (
        monte_carlo.results.dps_limit_states + [monte_carlo.results.dp_combine])

    for design_point_form, monte_carlo_design_point in zip(
            design_points_form, monte_carlo_design_points):
        print(
            f"{design_point_form.identifier}: "
            f"FORM beta={design_point_form.reliability_index}, "
            f"Monte Carlo beta={monte_carlo_design_point.reliability_index}")
        assert isclose(
            design_point_form.reliability_index,
            monte_carlo_design_point.reliability_index,
            abs_tol=0.10,
        )

        for form_alpha, monte_carlo_alpha in zip(
                design_point_form.alphas, monte_carlo_design_point.alphas):
            assert form_alpha.variable.name == monte_carlo_alpha.variable.name
            assert isclose(form_alpha.alpha, monte_carlo_alpha.alpha, abs_tol=0.10)
