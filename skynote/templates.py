"""
Note templates
"""

from datetime import datetime
from typing import Dict, List

from .models import Note


class TemplateManager:
    """Manage note templates"""
    
    TEMPLATES: Dict[str, str] = {
        "Meeting Notes": """# Meeting Notes

**Date:** {date}
**Attendees:** 
- 

**Agenda:**
1. 
2. 
3. 

**Notes:**
- 

**Action Items:**
- [ ] 
- [ ] 
- [ ] 

**Next Steps:**
- 

**Follow-up:**
- 
""",
        
        "Todo List": """# Todo List

**Created:** {date}

## High Priority
- [ ] 
- [ ] 
- [ ] 

## Medium Priority
- [ ] 
- [ ] 
- [ ] 

## Low Priority
- [ ] 
- [ ] 
- [ ] 

## Completed
- [x] 
""",
        
        "Journal Entry": """# Journal Entry

**Date:** {date}
**Time:** {time}

## Today's Highlights
- 

## Thoughts & Reflections
- 

## Gratitude
- 

## Tomorrow's Goals
- [ ] 
- [ ] 
- [ ] 
""",
        
        "Recipe": """# {title}

**Serves:** 
**Prep Time:** 
**Cook Time:** 

## Ingredients
- 
- 
- 
- 

## Instructions
1. 
2. 
3. 
4. 
5. 

## Notes
- 
""",
        
        "Project Plan": """# Project Plan: {title}

**Start Date:** {date}
**Target Date:** 

## Overview
- 

## Goals
- [ ] 
- [ ] 
- [ ] 

## Tasks
### Phase 1
- [ ] 
- [ ] 

### Phase 2
- [ ] 
- [ ] 

### Phase 3
- [ ] 
- [ ] 

## Resources
- 

## Notes
- 
""",
        
        "Book Notes": """# Book Notes: {title}

**Author:** 
**Date Started:** {date}
**Date Finished:** 

## Summary
- 

## Key Takeaways
- 
- 
- 

## Favorite Quotes
> 

## Personal Thoughts
- 

## Action Items
- [ ] 
- [ ] 
""",
        
        "Daily Standup": """# Daily Standup - {date}

## What I did yesterday
- 

## What I'm doing today
- 

## Blockers
- 

## Notes
- 
""",
        
        "Brainstorm": """# Brainstorm: {title}

**Date:** {date}

## Problem/Question
- 

## Ideas
- 
- 
- 
- 
- 

## Top 3 Ideas
1. 
2. 
3. 

## Next Steps
- [ ] 
- [ ] 
""",
    }
    
    @classmethod
    def get_template_names(cls) -> List[str]:
        """Get list of template names"""
        return list(cls.TEMPLATES.keys())
    
    @classmethod
    def create_note_from_template(cls, template_name: str, title: str = None) -> Note:
        """Create a note from a template"""
        if template_name not in cls.TEMPLATES:
            raise ValueError(f"Template '{template_name}' not found")
        
        template = cls.TEMPLATES[template_name]
        now = datetime.now()
        
        # Replace placeholders
        content = template.format(
            date=now.strftime("%Y-%m-%d"),
            time=now.strftime("%H:%M"),
            title=title or template_name
        )
        
        note = Note(
            title=title or template_name,
            content=content
        )
        
        return note
    
    @classmethod
    def get_template_preview(cls, template_name: str) -> str:
        """Get preview of template"""
        if template_name not in cls.TEMPLATES:
            return ""
        
        template = cls.TEMPLATES[template_name]
        now = datetime.now()
        
        return template.format(
            date=now.strftime("%Y-%m-%d"),
            time=now.strftime("%H:%M"),
            title="Preview"
        )

