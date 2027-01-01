def clamp(
    x: float | int,
    minimum: float|int,
    maximum: float|int
) -> float|int:
    """
    Constrain the value of ``x`` to the range [``minimum``, ``maximum``].
    :param float | int x: The value to constrain.
    :param float | int minimum: The minimum value for the range.
    :param float | int maximum: The maximum value for the range.
    :return float|int:
    """
    return min(max(x, minimum), maximum)
