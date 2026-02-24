"""
Video filter implementations.
Follows Single Responsibility Principle - each filter handles one concern.
"""
from typing import Optional, List
from core.interfaces import Filter


class ScaleFilter(Filter):
    """Video scaling filter."""
    
    def __init__(self, width: int, height: Optional[int] = -1):
        self.width = width
        self.height = height
    
    def build_filter_string(self) -> str:
        return f"scale={self.width}:{self.height}"
    
    def validate(self) -> bool:
        return self.width > 0


class FormatFilter(Filter):
    """Video pixel format filter."""
    
    VALID_FORMATS = ['yuv420p', 'yuv422p', 'yuv444p', 'rgb24']
    
    def __init__(self, format_name: str = 'yuv420p'):
        self.format_name = format_name
    
    def build_filter_string(self) -> str:
        return f"format={self.format_name}"
    
    def validate(self) -> bool:
        return self.format_name in self.VALID_FORMATS


class LogoOverlayFilter(Filter):
    """Logo overlay filter."""
    
    def __init__(
        self,
        logo_path: str,
        x: int = 10,
        y: int = 10,
        opacity: float = 1.0
    ):
        self.logo_path = logo_path
        self.x = x
        self.y = y
        self.opacity = opacity
    
    def build_filter_string(self) -> str:
        return f"movie={self.logo_path}[logo];[in][logo]overlay={self.x}:{self.y}"
    
    def validate(self) -> bool:
        import os
        return os.path.exists(self.logo_path) and 0 <= self.opacity <= 1


class AnimatedLogoFilter(Filter):
    """Animated logo overlay with squeeze effect."""
    
    def __init__(
        self,
        logo_path: str,
        x: str = "main_w*0",
        y: str = "main_h*0",
        animation_type: str = "squeeze"
    ):
        self.logo_path = logo_path
        self.x = x
        self.y = y
        self.animation_type = animation_type
    
    def build_filter_string(self) -> str:
        # Complex animation filter (from original code)
        filter_expr = (
            f"[1:v]setpts=PTS-STARTPTS[bg]; "
            f"[0:v]setpts=PTS-STARTPTS, "
            f"scale=-1:'if(lte(t,2),ih,if(between(t,2,3),ih-ih*.250*abs(sin((t-2)*4*PI/8)),"
            f"if(between(t,3,9),ih-ih*.250,if(lte(t,10),ih-ih*.250*abs(sin((t-2)*4*PI/8))))))':eval=frame[top];"
            f"[bg][top]overlay=x={self.x}:y={self.y}"
        )
        return filter_expr
    
    def validate(self) -> bool:
        import os
        return os.path.exists(self.logo_path)


class FilterChain:
    """Chain multiple filters together."""
    
    def __init__(self, filters: Optional[List[Filter]] = None):
        self.filters = filters or []
    
    def add_filter(self, filter_obj: Filter) -> None:
        """Add filter to chain."""
        if filter_obj.validate():
            self.filters.append(filter_obj)
        else:
            raise ValueError(f"Invalid filter: {filter_obj}")
    
    def build_filter_string(self) -> str:
        """Build combined filter string for FFmpeg."""
        if not self.filters:
            return ""
        
        filter_strings = [f.build_filter_string() for f in self.filters]
        return ",".join(filter_strings)
    
    def validate(self) -> bool:
        """Validate all filters in chain."""
        return all(f.validate() for f in self.filters)
