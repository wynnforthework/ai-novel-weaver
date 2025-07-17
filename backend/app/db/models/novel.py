# This file re-exports the models from the primary location to maintain backward compatibility
# Import models from the primary location
from ...models.novel import Novel, NovelConfig, Volume, Arc, Chapter
from ...db.session import Base  # Import Base from the session module

# Re-export the models and Base
__all__ = ['Novel', 'NovelConfig', 'Volume', 'Arc', 'Chapter', 'Base']