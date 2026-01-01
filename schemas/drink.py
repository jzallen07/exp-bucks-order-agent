"""Pydantic schemas for Starbucks drink orders."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DrinkType(str, Enum):
    """Available drink types."""
    LATTE = "latte"
    CAPPUCCINO = "cappuccino"
    COLD_BREW = "cold_brew"
    FRAPPUCCINO = "frappuccino"
    AMERICANO = "americano"
    ESPRESSO = "espresso"
    MOCHA = "mocha"
    MACCHIATO = "macchiato"


class Size(str, Enum):
    """Available drink sizes."""
    TALL = "tall"
    GRANDE = "grande"
    VENTI = "venti"
    TRENTA = "trenta"


class Milk(str, Enum):
    """Available milk options."""
    WHOLE = "whole"
    TWO_PERCENT = "2%"
    NONFAT = "nonfat"
    OAT = "oat"
    ALMOND = "almond"
    SOY = "soy"
    COCONUT = "coconut"


class Syrup(str, Enum):
    """Available syrup flavors."""
    VANILLA = "vanilla"
    CARAMEL = "caramel"
    HAZELNUT = "hazelnut"
    MOCHA = "mocha"
    PUMPKIN_SPICE = "pumpkin_spice"
    PEPPERMINT = "peppermint"
    CINNAMON_DOLCE = "cinnamon_dolce"


class Sweetener(str, Enum):
    """Available sweetener options."""
    SUGAR = "sugar"
    STEVIA = "stevia"
    HONEY = "honey"
    SPLENDA = "splenda"
    RAW_SUGAR = "raw_sugar"


class Topping(str, Enum):
    """Available topping options."""
    WHIPPED_CREAM = "whipped_cream"
    CARAMEL_DRIZZLE = "caramel_drizzle"
    MOCHA_DRIZZLE = "mocha_drizzle"
    CINNAMON = "cinnamon"
    VANILLA_POWDER = "vanilla_powder"
    CHOCOLATE_CURLS = "chocolate_curls"


class Drink(BaseModel):
    """A single drink in an order."""
    
    drink: DrinkType = Field(description="The type of drink")
    size: Size = Field(description="The size of the drink")
    milk: Optional[Milk] = Field(default=None, description="Type of milk")
    syrup: Optional[Syrup] = Field(default=None, description="Syrup flavor")
    sweetener: Optional[Sweetener] = Field(default=None, description="Sweetener type")
    topping: Optional[Topping] = Field(default=None, description="Topping option")
    quantity: int = Field(default=1, ge=1, le=10, description="Number of this drink")
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "drink": "latte",
                    "size": "grande",
                    "milk": "oat",
                    "syrup": "vanilla",
                    "quantity": 1
                }
            ]
        }
    }


class OrderRequest(BaseModel):
    """A complete order containing one or more drinks."""
    
    drinks: list[Drink] = Field(description="List of drinks in the order")
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "drinks": [
                        {
                            "drink": "latte",
                            "size": "grande",
                            "milk": "oat",
                            "syrup": "vanilla",
                            "quantity": 1
                        }
                    ]
                }
            ]
        }
    }


def get_schema_description() -> str:
    """Generate a human-readable description of the drink schema for the LLM."""
    return f"""
## Available Drink Options

### Drink Types
{', '.join([d.value for d in DrinkType])}

### Sizes
{', '.join([s.value for s in Size])}

### Milk Options
{', '.join([m.value for m in Milk])}

### Syrup Flavors
{', '.join([s.value for s in Syrup])}

### Sweeteners
{', '.join([s.value for s in Sweetener])}

### Toppings
{', '.join([t.value for t in Topping])}

### Order Structure
Each drink must have:
- drink (required): One of the drink types
- size (required): One of the available sizes
- milk (optional): Type of milk
- syrup (optional): Syrup flavor
- sweetener (optional): Sweetener type
- topping (optional): Topping option
- quantity (optional, default 1): Number of this drink (1-10)
"""

