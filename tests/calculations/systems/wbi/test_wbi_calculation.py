

def test_calculation():

    ##
    from probabilistic_library import Alpha
    from geoprob_pipe.calculations.systems.wbi.reliability_calculation import  (
        WBICalculation)
    from geoprob_pipe.calculations.systems.wbi.initial_input import INITIAL_INPUT

    obj = WBICalculation(distributions=INITIAL_INPUT)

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
            if alpha.alpha != 0.0:
                print(
                    f"  variable={alpha.variable.name}, "
                    f"alpha={alpha.alpha:.3f}, "
                    f"alpha_squared={alpha.alpha * alpha.alpha:.3f}")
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
        if alpha.alpha != 0.0:
            print(
                f"  variable={alpha.variable.name}, "
                f"alpha={alpha.alpha:.3f}, "
                f"alpha_squared={alpha.alpha * alpha.alpha:.3f}")
    alphas_values = [alpha.alpha for alpha in obj.results.dp_combine.alphas]
    invloedsfactoren = [value * value for value in alphas_values]
    sum_invloedsfactoren = round(sum(invloedsfactoren), 2)
    assert sum_invloedsfactoren == 1.00, \
        f"De som van de invloedsfactoren ({sum_invloedsfactoren=}) is niet gelijk aan aan 1.00."

 


def test_calculation_matches_crude_monte_carlo():
    from math import isclose

    from probabilistic_library import ReliabilityMethod
    from geoprob_pipe.calculations.systems.wbi.initial_input import (
        INITIAL_INPUT)
    from geoprob_pipe.calculations.systems.wbi.reliability_calculation import (
        WBICalculation)

    
    # Run FORM calculation
    form = WBICalculation(distributions=INITIAL_INPUT)
    form.run()

    # Run Monte Carlo calculation
    monte_carlo = WBICalculation(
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

    # assert that the validation messages count is zero for both FORM and Monte Carlo calculations
    assert form.validation_messages.cnt == 0
    assert monte_carlo.validation_messages.cnt == 0

    # assert that the sum of the influence factors for the combined design point is 1.00 for FORM and Monte Carlo calculations
    design_point_form = form.results.dp_combine
    alphas_values_form = [alpha.alpha for alpha in design_point_form.alphas]
    invloedsfactoren_form = [value * value for value in alphas_values_form]
    sum_invloedsfactoren_form = round(sum(invloedsfactoren_form), 2)
    assert sum_invloedsfactoren_form == 1.00, \
        f"De som van de invloedsfactoren FORM ({sum_invloedsfactoren_form=}) is niet gelijk aan aan 1.00."
    
    design_point_monte_carlo = monte_carlo.results.dp_combine
    alphas_values_monte_carlo = [alpha.alpha for alpha in design_point_monte_carlo.alphas]
    invloedsfactoren_monte_carlo = [value * value for value in alphas_values_monte_carlo]
    sum_invloedsfactoren_monte_carlo = round(sum(invloedsfactoren_monte_carlo), 2)
    assert sum_invloedsfactoren_monte_carlo == 1.00, \
        f"De som van de invloedsfactoren Monte Carlo ({sum_invloedsfactoren_monte_carlo=}) is niet gelijk aan aan 1.00."
    


    design_points_form = form.results.dps_limit_states + [form.results.dp_combine]
    monte_carlo_design_points = (
        monte_carlo.results.dps_limit_states + [monte_carlo.results.dp_combine])

    print("\n Vergelijking FORM en Monte Carlo design points en alphas:")

    for design_point_form, monte_carlo_design_point in zip(
            design_points_form, monte_carlo_design_points):
        print(
            f"{design_point_form.identifier}: "
            f"FORM beta={design_point_form.reliability_index}, "
            f"Monte Carlo beta={monte_carlo_design_point.reliability_index}")
        assert isclose(
            design_point_form.reliability_index,
            monte_carlo_design_point.reliability_index,
            abs_tol=0.05,
        )

        for form_alpha, monte_carlo_alpha in zip(
                design_point_form.alphas, monte_carlo_design_point.alphas):
            assert form_alpha.variable.name == monte_carlo_alpha.variable.name
            if form_alpha.alpha != 0.0 or monte_carlo_alpha.alpha != 0.0:
                print(
                    f"  {form_alpha.variable.name}: "
                    f"FORM alpha={form_alpha.alpha:.3f}, "
                    f"Monte Carlo alpha={monte_carlo_alpha.alpha:.3f}")
            assert isclose(form_alpha.alpha, monte_carlo_alpha.alpha, abs_tol=0.15)
