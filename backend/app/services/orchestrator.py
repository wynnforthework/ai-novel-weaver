from ..db.models.novel import Novel as NovelORM, Chapter as ChapterORM, Volume as VolumeORM, Arc as ArcORM
from .llm_service import LLMService
from .context_assembler import ContextAssembler
from ..core.memory.episodic import EpisodicLayer
from ..core.memory.semantic import SemanticLayer
from ..core.memory.world_state import WorldStateLayer
from ..core.memory.character import CharacterLayer
from ..core.agents.world_state import WorldStateAgent
from ..core.agents.character import CharacterAgent
from ..core.agents.planning import PlanningEvaluationAgent
from ..core.agents.blueprint import StoryBlueprintAgent
from ..core.agents.arc import ArcOutlineAgent
from ..core.agents.summary import SummaryAgent
from ..core.agents.content import ContentAgent
from ..core.agents.improve import GenericImproveAgent
from ..core.validators.world_consistency import WorldConsistencyValidator


class Orchestrator:
    """
    Drives the entire automated novel writing pipeline.
    """
    def __init__(self, novel: NovelORM, llm_service: LLMService):
        self.novel = novel
        self.llm_service = llm_service
        
        # Agents - must be initialized before layers that use them
        self.world_state_agent = WorldStateAgent(llm_service=self.llm_service)
        self.character_agent = CharacterAgent(llm_service=self.llm_service)
        self.planning_agent = PlanningEvaluationAgent(llm_service=self.llm_service)
        self.blueprint_agent = StoryBlueprintAgent(llm_service=self.llm_service)
        self.arc_agent = ArcOutlineAgent(llm_service=self.llm_service)
        self.summary_agent = SummaryAgent(llm_service=self.llm_service)
        self.content_agent = ContentAgent(llm_service=self.llm_service)
        self.improve_agent = GenericImproveAgent(llm_service=self.llm_service)

        # Validators
        self.world_consistency_validator = WorldConsistencyValidator(llm_service=self.llm_service)

        # Memory Fabric
        self.episodic_layer = EpisodicLayer(recent_chapters=self.get_all_chapters())
        self.semantic_layer = SemanticLayer()
        # Initialize semantic layer with existing content
        for chapter in self.get_all_chapters():
            self.semantic_layer.update(chapter)
            
        self.world_state_layer = WorldStateLayer(world_state_agent=self.world_state_agent) # This will need to be loaded/built
        self.character_layer = CharacterLayer(character_agent=self.character_agent) # This will need to be loaded/built

        self.memory_layers = [
            self.episodic_layer, 
            self.semantic_layer, 
            self.world_state_layer,
            self.character_layer
        ]
        # Pass the config dictionary from the ORM model
        self.context_assembler = ContextAssembler(self.memory_layers, self.novel.config or {})

    def get_all_chapters(self) -> list[ChapterORM]:
        """Helper to get all chapters from the novel object."""
        return [
            chapter
            for volume in self.novel.volumes
            for arc in volume.arcs
            for chapter in arc.chapters
        ]

    def run_cycle(self):
        """
        Runs a single creation cycle, from planning to chapter generation.
        """
        print("\n--- Starting New Creation Cycle ---")

        # 1. Decide what to do next
        decision = self.planning_agent.execute(self.novel)

        if decision == "GENERATE_NEW_VOLUME":
            self.generate_new_volume()
            # After creating a new volume, we should immediately create the first arc
            self.generate_new_arc()
        elif decision == "GENERATE_NEW_ARC":
            self.generate_new_arc()
        
        # Always generate a chapter after planning is done (or if it was the plan)
        self.generate_new_chapter()
        
        print("--- Creation Cycle Finished ---")

    def regenerate_chapter_content(self, chapter: ChapterORM) -> ChapterORM:
        """
        Regenerates the content for a single chapter based on its summary,
        using the novel's current settings.
        """
        print(f"\n--- Regenerating Content for Chapter: {chapter.title} ---")
        
        # 1. Get novel configuration
        config = self.novel.config or {}
        language = config.get("language", "Chinese")
        word_count_min = config.get("word_count_min", 300)
        word_count_max = config.get("word_count_max", 1000)

        # 2. Assemble context (excluding the chapter being regenerated)
        query = f"Context for rewriting the chapter '{chapter.title}'."
        # Temporarily remove the chapter to avoid it being used as its own context
        original_arc_chapters = chapter.arc.chapters[:]
        chapter.arc.chapters = [c for c in original_arc_chapters if c.id != chapter.id]
        context = self.context_assembler.assemble(query)
        chapter.arc.chapters = original_arc_chapters # Restore chapters

        # 3. Generate new content
        new_content = self.content_agent.execute(
            summary=chapter.summary,
            context=context,
            language=language,
            word_count_min=word_count_min,
            word_count_max=word_count_max
        )
        
        chapter.content = new_content
        chapter.version += 1 # Increment version
        
        # 4. Run through quality loop
        try:
            final_chapter = self._run_quality_loop(chapter)
        except Exception as e:
            print(f"Error during chapter regeneration quality loop: {e}")
            # Revert content on failure? For now, we'll just log and return.
            return chapter 
            
        # 5. Update memory fabric
        print("Updating memory fabric with regenerated chapter...")
        self.episodic_layer.update(final_chapter)
        self.semantic_layer.update(final_chapter)
        self.world_state_layer.update(final_chapter)
        self.character_layer.update(final_chapter)
        
        return final_chapter


    def generate_new_volume(self):
        """
        Orchestrates the generation of a new volume.
        """
        print("Orchestrating new volume generation...")
        volume_count = len(self.novel.volumes)
        pacing_metadata = {"current_word_count": 0, "target_word_count": 100000} # Placeholder
        
        blueprint = self.blueprint_agent.execute(self.novel.high_level_concept, pacing_metadata)
        
        new_volume = VolumeORM(
            title=f"Volume {volume_count + 1}",
            blueprint=blueprint
        )
        self.novel.volumes.append(new_volume)
        print(f"Successfully generated and persisted '{new_volume.title}'")

    def generate_new_arc(self):
        """
        Orchestrates the generation of a new plot arc.
        """
        print("Orchestrating new arc generation...")
        if not self.novel.volumes:
            # This should not happen if logic is correct, but as a safeguard
            self.generate_new_volume()

        current_volume = self.novel.volumes[-1]
        arc_count = len(current_volume.arcs)
        context = self.context_assembler.assemble("Context for planning the next plot arc.")

        outline = self.arc_agent.execute(current_volume.blueprint, context)

        new_arc = ArcORM(
            title=f"Arc {arc_count + 1}",
            summary=outline
        )
        current_volume.arcs.append(new_arc)
        print(f"Successfully generated and persisted '{new_arc.title}' in '{current_volume.title}'")

    def _run_quality_loop(self, chapter_draft: ChapterORM) -> ChapterORM:
        """
        Runs the generated chapter through the 'Validate & Improve' loop.
        """
        max_retries = 2
        for i in range(max_retries + 1):
            print(f"\n--- Quality Loop: Iteration {i + 1}/{max_retries + 1} ---")
            
            # 1. Run all validators
            world_state = self.world_state_layer.state
            world_validation = self.world_consistency_validator.execute(chapter_draft, world_state)
            
            # In a full implementation, you'd run more validators here.
            all_feedback = []
            if not world_validation.passed:
                all_feedback.append(world_validation.reason)
            
            # 2. Check if loop should end
            if not all_feedback:
                print("Quality loop passed. Finalizing chapter.")
                chapter_draft.version = i + 1
                return chapter_draft
            
            # 3. If it's the last iteration and it still failed, break
            if i == max_retries:
                print("Max retries reached. Failing chapter generation.")
                raise Exception(f"Chapter failed quality validation after {max_retries} retries. Feedback: {all_feedback}")

            # 4. Improve the chapter
            print("Quality loop failed. Improving chapter...")
            config = self.novel.config or {}
            new_content = self.improve_agent.execute(
                original_content=chapter_draft.content,
                summary=chapter_draft.summary,
                feedback=all_feedback,
                language=config.get("language", "Chinese"),
                word_count_min=config.get("word_count_min", 300),
                word_count_max=config.get("word_count_max", 1000)
            )
            chapter_draft.content = new_content
        
        # This part should not be reached due to the logic above.
        raise Exception("Exited quality loop unexpectedly.")

    def generate_new_chapter(self):
        """
        Orchestrates the generation of a new chapter.
        """
        print("Orchestrating new chapter generation...")
        
        if not self.novel.volumes or not self.novel.volumes[-1].arcs:
            # Safeguard if called in an invalid state
            print("ERROR: Cannot generate a chapter without a volume and an arc.")
            return

        current_arc = self.novel.volumes[-1].arcs[-1]
        chapter_count = len(current_arc.chapters)
        
        query = "What is the immediate context for the next scene?"
        context = self.context_assembler.assemble(query)
        
        # Initial Draft Generation
        summary = self.summary_agent.execute(arc_outline=current_arc.summary, context=context)
        
        config = self.novel.config or {}
        content = self.content_agent.execute(
            summary=summary, 
            context=context,
            language=config.get("language", "Chinese"),
            word_count_min=config.get("word_count_min", 300),
            word_count_max=config.get("word_count_max", 1000)
        )

        chapter_draft = ChapterORM(
            title=f"Chapter {chapter_count + 1}",
            summary=summary,
            content=content,
            version=1
        )
        
        try:
            # Run the full quality loop
            final_chapter = self._run_quality_loop(chapter_draft)
        except Exception as e:
            print(f"Error during chapter generation quality loop: {e}")
            return None # Or handle the error as needed

        # Persist the validated chapter
        current_arc.chapters.append(final_chapter)
        print(f"Successfully generated Chapter '{final_chapter.title}' (Version {final_chapter.version})")
        
        # Update ALL relevant memory layers with the final, validated version
        print("Updating memory fabric...")
        self.episodic_layer.update(final_chapter)
        self.semantic_layer.update(final_chapter)
        self.world_state_layer.update(final_chapter)
        self.character_layer.update(final_chapter)
        
        return final_chapter

if __name__ == '__main__':
    # This block is for direct script testing and now requires a database session.
    from ..db.session import SessionLocal
    from ..crud import novel as novel_crud, chapter as chapter_crud

    db = SessionLocal()
    try:
        print("--- Initializing for direct script execution ---")
        llm_service = LLMService()
        
        # Get or create the default novel from the database
        print("Loading novel from database...")
        novel_orm = novel_crud.get_or_create_novel(db, novel_id=1)
        
        # Initialize and run the orchestrator
        orchestrator = Orchestrator(novel_orm, llm_service)
        
        print("\n--- RUNNING A CYCLE ---")
        orchestrator.run_cycle()

        # Example of regenerating a chapter
        # all_chapters = orchestrator.get_all_chapters()
        # if all_chapters:
        #     print("\n--- REGENERATING A CHAPTER ---")
        #     orchestrator.regenerate_chapter_content(all_chapters[0])
        
        # The changes are in memory; we need to commit them to see them in the DB
        print("\n--- SAVING NOVEL STATE TO DB ---")
        novel_crud.update_novel(db, novel=novel_orm)
        print("Save complete.")

    except ValueError as e:
        print(f"\nFailed to initialize LLMService: {e}")
        print("Please ensure your OPENAI_API_KEY is set correctly in a .env file in the 'backend' directory.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        db.close() 