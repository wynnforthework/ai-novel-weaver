# from fastapi import APIRouter, Depends
# from pydantic import BaseModel
# from sqlalchemy.orm import Session

# from ...db.session import SessionLocal, engine
# from ...crud import novel as novel_crud, chapter as chapter_crud
# from ...services.llm_service import LLMService
# from ...services.orchestrator import Orchestrator

# router = APIRouter()

# class AssistantRequest(BaseModel):
#     novel_id: int
#     command: str

# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# @router.post("/command")
# def process_command(request: AssistantRequest, db: Session = Depends(get_db)):
#     """
#     Processes a natural language command from the user.
#     """
#     llm_service = LLMService()
#     novel = novel_crud.get_novel(db, novel_id=request.novel_id)
#     orchestrator = Orchestrator(novel, llm_service)

#     command = request.command.lower()
    
#     # Simple command parsing logic
#     if "generate" in command and "chapter" in command:
#         new_chapter = orchestrator.generate_new_chapter()
#         if new_chapter:
#             novel_crud.update_novel(db, novel=novel)
#             return {"response": f"Generated new chapter: '{new_chapter.title}'", "data": new_chapter}
#         else:
#             return {"response": "Failed to generate a new chapter. Please check the server logs."}
    
#     elif "regenerate" in command and "chapter" in command:
#         # For this to work, we'd need to parse the chapter ID from the command.
#         # This is a placeholder for a more complex implementation.
#         # For now, let's assume we regenerate the *last* chapter.
#         last_chapter = orchestrator.get_all_chapters()[-1]
#         if last_chapter:
#             regenerated_chapter = orchestrator.regenerate_chapter_content(last_chapter)
#             novel_crud.update_novel(db, novel=novel)
#             return {"response": f"Regenerated chapter: '{regenerated_chapter.title}'", "data": regenerated_chapter}
#         else:
#             return {"response": "No chapter found to regenerate."}
    
#     # Fallback for unknown commands
#     return {"response": "I'm not sure how to handle that command. Try 'generate a new chapter'."} 