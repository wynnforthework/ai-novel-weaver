from typing import cast, Any, Optional
from ..db.models.novel import Novel as NovelORM, Chapter as ChapterORM, Volume as VolumeORM, Arc as ArcORM
from ..schemas.novel import ChapterRegenerateConfig, ChapterCreateConfig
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
import json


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
        # Pass the config dictionary from the ORM model, casting to satisfy linter
        self.context_assembler = ContextAssembler(self.memory_layers, cast(dict, self.novel.config) or {})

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

    def regenerate_chapter_content(self, chapter: ChapterORM, config_override: ChapterRegenerateConfig) -> ChapterORM:
        """
        Regenerates the content for a single chapter based on its summary,
        using the novel's current settings and allowing overrides.
        """
        print(f"\n--- Regenerating Content for Chapter: {chapter.title} ---")
        
        # Create a draft copy to avoid modifying the original chapter object directly
        # during the generation process.
        chapter_draft = ChapterORM(
            id=chapter.id,
            title=chapter.title,
            summary=chapter.summary,
            content=chapter.content,
            version=chapter.version,
            arc=chapter.arc,
            arc_id=chapter.arc_id
        )

        # 1. Apply overrides from config to the draft
        if config_override.title:
            chapter_draft.title = config_override.title
        if config_override.summary:
            chapter_draft.summary = config_override.summary

        # 2. Get novel configuration and apply overrides
        config = self.novel.config or {}
        language = config.get("language", "Chinese")
        word_count_min = config_override.word_count_min or config.get("word_count_min", 300)
        word_count_max = config_override.word_count_max or config.get("word_count_max", 1000)

        # 3. Assemble context (excluding the chapter being regenerated)
        query = f"Context for rewriting the chapter '{chapter_draft.title}'."
        # Temporarily remove the chapter to avoid it being used as its own context
        original_arc_chapters = chapter.arc.chapters[:]
        # Use the ID of the original chapter to filter it out
        chapter.arc.chapters = [c for c in original_arc_chapters if c.id != chapter.id]
        context = self.context_assembler.assemble(query)
        chapter.arc.chapters = original_arc_chapters # Restore chapters

        # 4. Generate new content
        new_content = self.content_agent.execute(
            summary=cast(str, chapter_draft.summary),
            context=context,
            language=language,
            word_count_min=word_count_min,
            word_count_max=word_count_max
        )
        
        chapter_draft.content = new_content
        
        # 5. Run through quality loop
        try:
            final_chapter_data = self._run_quality_loop(chapter_draft)
        except Exception as e:
            print(f"Error during chapter regeneration quality loop: {e}")
            return chapter # Return original chapter on failure

        # 6. Update the original chapter with the validated data
        chapter.title = final_chapter_data.title
        chapter.summary = final_chapter_data.summary
        chapter.content = final_chapter_data.content
        chapter.version = final_chapter_data.version + 1
            
        # 7. Update memory fabric
        print("Updating memory fabric with regenerated chapter...")
        self.episodic_layer.update(chapter)
        self.semantic_layer.update(chapter)
        self.world_state_layer.update(chapter)
        self.character_layer.update(chapter)
        
        return chapter


    def generate_new_volume(self):
        """
        Orchestrates the generation of a new volume.
        """
        print("Orchestrating new volume generation...")
        volume_count = len(self.novel.volumes)
        pacing_metadata = {"current_word_count": 0, "target_word_count": 100000} # Placeholder
        
        blueprint = self.blueprint_agent.execute(cast(str, self.novel.high_level_concept), pacing_metadata)
        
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

        outline = self.arc_agent.execute(cast(str, current_volume.blueprint), context)

        new_arc = ArcORM(
            title=f"Arc {arc_count + 1}",
            summary=outline
        )
        current_volume.arcs.append(new_arc)
        print(f"Successfully generated and persisted '{new_arc.title}' in '{current_volume.title}'")

    def _run_quality_loop(self, chapter_draft: ChapterORM) -> ChapterORM:
        """
        Runs the generated chapter through the 'Validate & Improve' loop.
        This method should operate on the draft and not commit changes to the main novel object.
        """
        max_retries = 2
        # Work on a copy of the draft to avoid modifying it directly in the loop
        current_draft = chapter_draft
        
        for i in range(max_retries + 1):
            print(f"\n--- Quality Loop: Iteration {i + 1}/{max_retries + 1} ---")
            
            # 1. Run all validators
            world_state = self.world_state_layer.state
            world_validation = self.world_consistency_validator.execute(current_draft, world_state)
            
            # In a full implementation, you'd run more validators here.
            all_feedback = []
            if not world_validation.passed:
                all_feedback.append(world_validation.reason)
            
            # 2. Check if loop should end
            if not all_feedback:
                print("Quality loop passed. Finalizing chapter.")
                current_draft.version = i + 1 
                return current_draft
            
            # 3. If it's the last iteration and it still failed, break
            if i == max_retries:
                print("Max retries reached. Failing chapter generation.")
                raise Exception(f"Chapter failed quality validation after {max_retries} retries. Feedback: {all_feedback}")

            # 4. Improve the chapter
            print("Quality loop failed. Improving chapter...")
            config = self.novel.config or {}
            new_content = self.improve_agent.execute(
                original_content=cast(str, current_draft.content),
                summary=cast(str, current_draft.summary),
                feedback=all_feedback,
                language=config.get("language", "Chinese"),
                word_count_min=config.get("word_count_min", 300),
                word_count_max=config.get("word_count_max", 1000)
            )
            current_draft.content = new_content
        
        # This part should not be reached due to the logic above.
        raise Exception("Exited quality loop unexpectedly.")

    def kickstart_novel(self) -> ChapterORM | None:
        """
        For a new novel with no content, generates the first volume, first arc,
        and first chapter in one go.
        """
        print(f"--- Kickstarting Novel: {self.novel.title} ---")
        if self.novel.volumes:
            print("Novel already has content. Aborting kickstart.")
            return None
        
        # 1. Generate Volume
        self.generate_new_volume()
        
        # 2. Generate Arc
        self.generate_new_arc()

        # 3. Generate Chapter
        # At this point, the newly created arc is the last one in the last volume.
        newly_created_arc = self.novel.volumes[-1].arcs[-1]
        new_chapter = self.generate_new_chapter_for_arc(arc=newly_created_arc)

        if new_chapter:
            print(f"--- Novel Kickstart Successful for: {self.novel.title} ---")
        else:
            print(f"--- Novel Kickstart Failed for: {self.novel.title} ---")
            
        return new_chapter

    def generate_new_chapter_for_arc(self, arc: ArcORM, config_override: Optional[ChapterCreateConfig] = None) -> ChapterORM | None:
        """
        Orchestrates the generation of a new chapter for a specific arc.
        """
        # If no specific arc is provided, find the last one
        if not arc:
            if not self.novel.volumes or not self.novel.volumes[-1].arcs:
                # This case should ideally be handled by the planning agent
                print("No arc to generate chapter for. Need to generate an arc first.")
                return None
            arc = self.novel.volumes[-1].arcs[-1]

        print(f"Orchestrating new chapter generation for arc: {arc.title}...")
        
        # Get the last chapter to provide it as context
        last_chapter = arc.chapters[-1] if arc.chapters else None
        
        # Assemble context. If there is a previous chapter, add it to the query.
        context_query = f"What is the immediate context for the next scene in the arc '{arc.title}'?"
        if last_chapter:
            context_query += f"\nThe previous chapter ended with: {last_chapter.content[-500:]}" # Add last 500 chars

        context = self.context_assembler.assemble(context_query)
        
        # Determine summary: use override or generate new. Respects empty string as a valid override.
        summary = config_override.summary if config_override and config_override.summary is not None else self.summary_agent.execute(arc_outline=cast(str, arc.summary), context=context)

        # Determine title using total chapter count for the novel
        total_chapter_count = len(self.get_all_chapters())
        title = config_override.title if config_override and config_override.title else f"第{total_chapter_count + 1}章"

        # Determine word count
        novel_config = self.novel.config or {}
        word_count_min = novel_config.get("word_count_min", 300)
        word_count_max = novel_config.get("word_count_max", 1000)
        if config_override:
            word_count_min = config_override.word_count_min or word_count_min
            word_count_max = config_override.word_count_max or word_count_max

        content = self.content_agent.execute(
            summary=summary, 
            context=context,
            language=novel_config.get("language", "Chinese"),
            word_count_min=word_count_min,
            word_count_max=word_count_max,
            existing_title=config_override.title if config_override else None
        )
        
        new_chapter_draft = ChapterORM(
            title=title,
            summary=summary,
            content=content
        )
        
        # Run through quality loop
        try:
            final_chapter = self._run_quality_loop(new_chapter_draft)
        except Exception as e:
            print(f"Error during chapter generation quality loop: {e}")
            return None # Indicate failure

        # Add to the arc and update memory
        arc.chapters.append(final_chapter)
        
        print("Updating memory fabric with new chapter...")
        self.episodic_layer.update(final_chapter)
        self.semantic_layer.update(final_chapter)
        self.world_state_layer.update(final_chapter)
        self.character_layer.update(final_chapter)
        
        print(f"Successfully generated and persisted '{final_chapter.title}' in '{arc.title}'")
        return final_chapter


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
        return self.generate_new_chapter_for_arc(arc=current_arc)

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