from src.data.mock_data import USER_DEPOSITS, DEPOSIT_CATALOG

def list_open_deposits():
    """
    Получить список всех текущих активных (открытых) депозитов клиента.
    """
    open_deposits = [d for d in USER_DEPOSITS if d["status"] == "открыт"]
    return {
        "status": "success",
        "data": open_deposits
    }

def get_deposit_info(deposit_type: str):
    """
    Получить информацию по конкретному типу депозита.
    """
    target_type = deposit_type.strip().lower().replace(" ", "_").replace("+", "_plus")
    
    if target_type in DEPOSIT_CATALOG:
        return {
            "status": "success",
            "data": DEPOSIT_CATALOG[target_type]
        }
    
    return {
        "status": "error",
        "message": f"Deposit type '{deposit_type}' not found. Available options: {', '.join(DEPOSIT_CATALOG.keys())}"
    }

def close_deposit(deposit_name: str):
    """
    Инициировать досрочное закрытие депозита по имени.
    """
    deposit = next((d for d in USER_DEPOSITS if d["name"].lower() == deposit_name.lower().strip()), None)
    
    if not deposit:
        return {"status": "error", "message": f"Депозит '{deposit_name}' не найден."}
    
    if deposit["status"] == "закрыт":
        return {"status": "error", "message": f"Депозит '{deposit['name']}' уже закрыт."}
    
    if deposit["type"] == "Универсальный":
        return {
            "status": "rejected", 
            "message": "Универсальный депозит нельзя закрыть досрочно. Средства вернутся в конце срока."
        }
    
    return {
        "status": "success",
        "message": f"Депозит '{deposit['name']}' успешно закрыт досрочно. Деньги вернутся на счёт."
    }

TOOL_MAP = {
    "list_open_deposits": list_open_deposits,
    "get_deposit_info": get_deposit_info,
    "close_deposit": close_deposit
}

OPENAI_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_open_deposits",
            "description": "Получить список активных депозитов пользователя.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_deposit_info",
            "description": "Получить условия депозитов банка.",
            "parameters": {
                "type": "object",
                "properties": {
                    "deposit_type": {
                        "type": "string",
                        "description": "Тип депозита (например, 'Универсальный', 'Универсальный+')"
                    }
                },
                "required": ["deposit_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "close_deposit",
            "description": "Закрыть депозит пользователя досрочно.",
            "parameters": {
                "type": "object",
                "properties": {
                    "deposit_name": {
                        "type": "string",
                        "description": "Название депозита (например 'на отпуск')"
                    }
                },
                "required": ["deposit_name"]
            }
        }
    }
]
