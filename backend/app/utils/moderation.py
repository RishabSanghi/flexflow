import openai
from fastapi import HTTPException

async def check_content_moderation(text: str) -> bool:
    try:
        response = openai.moderations.create(input=text)
        result = response.results[0]
        
        if result.flagged:
            categories = [k for k, v in result.categories.model_dump().items() if v]
            raise HTTPException(
                status_code=400, 
                detail=f"Content flagged for: {', '.join(categories)}"
            )
        return True
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))