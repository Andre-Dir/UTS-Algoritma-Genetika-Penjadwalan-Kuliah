"""Jalankan: python test_config_modes.py (tanpa pustaka UI)."""
from src.config_modes import get_automatic_config, choose_operators, AUTOMATIC_SEED
from src.genetic_timetable import GAConfig


def main():
    defaults = get_automatic_config()
    assert isinstance(defaults, GAConfig)
    assert (defaults.population_size, defaults.max_generations, defaults.crossover_rate,
            defaults.mutation_rate, defaults.elitism, AUTOMATIC_SEED) == (100, 350, 0.85, 0.09, 2, 101)
    assert [choose_operators(i, 10) for i in range(10)] == (
        [('roulette', 'one_point')]*5 + [('tournament', 'uniform')]*5
    )
    assert choose_operators(0, 1) == ('tournament','uniform')
    assert all(choose_operators(i,10,'roulette','uniform') == ('roulette','uniform') for i in range(10))
    assert choose_operators(0,1,'roulette','one_point') == ('roulette','one_point')
    for bad in [(-1,10,'bergantian','bergantian'),(10,10,'bergantian','bergantian'),
                (0,3,'bergantian','bergantian'),(0,1,'unknown','uniform'),
                (0,10,'roulette','bad')]:
        try:
            choose_operators(*bad)
            raise AssertionError('Kombinasi invalid seharusnya ditolak')
        except ValueError:
            pass
    print('OK: preset, kebijakan 1/10 run, mode manual dan validasi konfigurasi')


if __name__ == '__main__':
    main()
