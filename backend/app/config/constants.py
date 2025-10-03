MODEL_CREDIT_COSTS = {
    # Chat models (credits per token slab)
    "llama-3-8b-instruct": {
        "base_tokens": 500,
        "token_cost": 1,  # 1 credit for first 500 tokens
        "increment_cost": 1  # 1 credit per 500 tokens after that
    },
    "deepseek-v3.2-exp": {
        "base_tokens": 500,
        "token_cost": 1,
        "increment_cost": 1
    },
    "deepseek-r1": {
        "base_tokens": 500,
        "token_cost": 2,
        "increment_cost": 2
    },

    "gpt-5-mini": {
        "base_tokens": 500,
        "token_cost": 3,
        "increment_cost": 3
    },
    "gpt-5": {
        "base_tokens": 500,
        "token_cost": 4,
        "increment_cost": 4
    },
    "claude-3.5-haiku": {
        "base_tokens": 500,
        "token_cost": 2,
        "increment_cost": 2
    },
    "claude-4.5-sonnet": {
        "base_tokens": 500,
        "token_cost": 4,
        "increment_cost": 4
    },

    "gemini-2.5-flash": {
        "base_tokens": 500,
        "token_cost": 1,
        "increment_cost": 1
    },
    "gemini-2.5-pro": {
        "base_tokens": 500,
        "token_cost": 4,
        "increment_cost": 4
    },
    # Image models remain fixed
    "sdxl-lightning-4step": 1,
    "flux-schnell": 1,
    "sticker-maker": 1
}