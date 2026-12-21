import numpy as np


def function_to_integrate(x, k, function_type='sin'):
    """
    Значение подынтегральной функции в точке x.

    Функция одна для всех версий программы (последовательной, Pool и MPI),
    поэтому по заданию №3 она лежит в отдельном модуле, а остальные файлы
    её импортируют. Вариант 23: function_type='exp', f(x) = k * e^(-x), k = 1.5.

    Параметры:
    ----------
    x : float
        Точка, в которой считается значение
    k : float
        Коэффициент функции
    function_type : str
        Тип функции: 'sin', 'x2', 'exp'
    """
    if function_type == 'sin':
        return k * np.sin(x)
    elif function_type == 'x2':
        return k * x * x
    elif function_type == 'exp':       # вариант 23: f(x) = k·e^(−x), k = 1.5
        return k * np.exp(-x)
    else:
        raise ValueError(f"Неизвестный тип функции: {function_type}")
