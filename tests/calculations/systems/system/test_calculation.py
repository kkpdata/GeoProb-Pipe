"""Scope of this test:

for each model (wbi, model4a, moria):
    - Run the reliability calculation for the system
    - assert zero validation messages for the calculation
    - Print convergence status for each design point (limit states (Zu, Zh and Zp) and combined)
    - Print the reliability index for each design point (limit states and combined)
    - assert that the sum of influence factors equals 1.00 for both limit state and combined design points.
    - match the results of the FORM method with crude Monte Carlo results
"""


def test_calculation():
    from math import isclose

    from probabilistic_library import ReliabilityMethod
    from geoprob_pipe.calculations.systems.mappers.initial_input import (
        INITIAL_INPUT_MAPPER)
    from geoprob_pipe.calculations.systems.model4a.reliability_calculation import (
        Model4aCalculation)
    from geoprob_pipe.calculations.systems.moria.reliability_calculation import (
        MORIACalculation)
    from geoprob_pipe.calculations.systems.wbi.reliability_calculation import (
        WBICalculation)

    models = [
        ("model4a", Model4aCalculation),
        ("moria", MORIACalculation),
        ("wbi", WBICalculation),
    ]

    for model_name, calculation_class in models:
        form = calculation_class(
            distributions=INITIAL_INPUT_MAPPER[model_name]["input"])
        form.run()

        monte_carlo = calculation_class(
            distributions=INITIAL_INPUT_MAPPER[model_name]["input"],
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

        print(f"\n{model_name}:")
        for design_point_form, monte_carlo_design_point in zip(
                design_points_form, monte_carlo_design_points):
            print(
                f"{design_point_form.identifier}: "
                f"FORM converged={design_point_form.is_converged}, "
                f"Monte Carlo converged={monte_carlo_design_point.is_converged}")
            print(
                f"  FORM beta={design_point_form.reliability_index}, "
                f"Monte Carlo beta={monte_carlo_design_point.reliability_index}")

            assert isclose(
                design_point_form.reliability_index,
                monte_carlo_design_point.reliability_index,
                abs_tol=0.1,
            )

            for design_point in (design_point_form, monte_carlo_design_point):
                alphas_values = [alpha.alpha for alpha in design_point.alphas]
                influence_factors = [value * value for value in alphas_values]
                sum_influence_factors = round(sum(influence_factors), 2)
                assert sum_influence_factors == 1.00, (
                    f"{model_name} {design_point.identifier}: de som van de "
                    f"invloedsfactoren ({sum_influence_factors=}) is niet gelijk aan 1.00.")

            for form_alpha, monte_carlo_alpha in zip(
                    design_point_form.alphas, monte_carlo_design_point.alphas):
                assert form_alpha.variable.name == monte_carlo_alpha.variable.name
                if form_alpha.alpha != 0.0 or monte_carlo_alpha.alpha != 0.0:
                    print(
                        f"  {form_alpha.variable.name}: "
                        f"FORM alpha={form_alpha.alpha:.3f}, "
                        f"Monte Carlo alpha={monte_carlo_alpha.alpha:.3f}")
                assert isclose(
                    form_alpha.alpha,
                    monte_carlo_alpha.alpha,
                    abs_tol=0.15,
                )
