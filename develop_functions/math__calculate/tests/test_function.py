import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_addition():
    data = InputDataSchema(number1=5, number2=3, operation="+")
    result = await main_func(data)
    assert result.result == 8


@pytest.mark.asyncio
async def test_subtraction():
    data = InputDataSchema(number1=5, number2=3, operation="-")
    result = await main_func(data)
    assert result.result == 2


@pytest.mark.asyncio
async def test_multiplication():
    data = InputDataSchema(number1=5, number2=3, operation="*")
    result = await main_func(data)
    assert result.result == 15


@pytest.mark.asyncio
async def test_division():
    data = InputDataSchema(number1=6, number2=3, operation="/")
    result = await main_func(data)
    assert result.result == 2


@pytest.mark.asyncio
async def test_division_by_zero():
    data = InputDataSchema(number1=6, number2=0, operation="/")
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        await main_func(data)


@pytest.mark.asyncio
async def test_exponentiation():
    data = InputDataSchema(number1=5, number2=3, operation="**")
    result = await main_func(data)
    assert result.result == 125


@pytest.mark.asyncio
async def test_modulus():
    data = InputDataSchema(number1=5, number2=3, operation="%")
    result = await main_func(data)
    assert result.result == 2

    data = InputDataSchema(number1=5, number2=0, operation="%")
    with pytest.raises(ValueError, match="Cannot calculate modulus with zero"):
        await main_func(data)


@pytest.mark.asyncio
async def test_floor_division():
    data = InputDataSchema(number1=5, number2=3, operation="//")
    result = await main_func(data)
    assert result.result == 1

    data = InputDataSchema(number1=5, number2=0, operation="//")
    with pytest.raises(ValueError, match="Cannot perform floor division by zero"):
        await main_func(data)


@pytest.mark.asyncio
async def test_invalid_operation():
    data = InputDataSchema(number1=5, number2=3, operation="invalid")
    with pytest.raises(ValueError, match="Invalid operation"):
        await main_func(data)
