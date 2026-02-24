"""
Unit tests for video filter implementations.
"""
import pytest
from pathlib import Path


class TestScaleFilter:
    """Test ScaleFilter class."""
    
    def test_build_filter_string(self):
        """Test building scale filter string."""
        from filters.video_filters import ScaleFilter
        
        filter_obj = ScaleFilter(1920, 1080)
        filter_str = filter_obj.build_filter_string()
        
        assert filter_str == "scale=1920:1080"
    
    def test_auto_height(self):
        """Test automatic height calculation."""
        from filters.video_filters import ScaleFilter
        
        filter_obj = ScaleFilter(1280, -1)
        filter_str = filter_obj.build_filter_string()
        
        assert filter_str == "scale=1280:-1"
    
    def test_validate_success(self):
        """Test validation of valid scale."""
        from filters.video_filters import ScaleFilter
        
        filter_obj = ScaleFilter(1920, 1080)
        assert filter_obj.validate() is True
    
    def test_validate_failure(self):
        """Test validation of invalid scale."""
        from filters.video_filters import ScaleFilter
        
        filter_obj = ScaleFilter(0, 1080)
        assert filter_obj.validate() is False
        
        filter_obj = ScaleFilter(-100, 1080)
        assert filter_obj.validate() is False


class TestFormatFilter:
    """Test FormatFilter class."""
    
    def test_build_filter_string(self):
        """Test building format filter string."""
        from filters.video_filters import FormatFilter
        
        filter_obj = FormatFilter("yuv420p")
        filter_str = filter_obj.build_filter_string()
        
        assert filter_str == "format=yuv420p"
    
    def test_validate_valid_formats(self):
        """Test validation of valid formats."""
        from filters.video_filters import FormatFilter
        
        valid_formats = ['yuv420p', 'yuv422p', 'yuv444p', 'rgb24']
        
        for fmt in valid_formats:
            filter_obj = FormatFilter(fmt)
            assert filter_obj.validate() is True
    
    def test_validate_invalid_format(self):
        """Test validation of invalid format."""
        from filters.video_filters import FormatFilter
        
        filter_obj = FormatFilter("invalid_format")
        assert filter_obj.validate() is False


class TestLogoOverlayFilter:
    """Test LogoOverlayFilter class."""
    
    def test_build_filter_string(self, mock_logo_file):
        """Test building logo overlay filter string."""
        from filters.video_filters import LogoOverlayFilter
        
        filter_obj = LogoOverlayFilter(mock_logo_file, x=10, y=10)
        filter_str = filter_obj.build_filter_string()
        
        assert "movie=" in filter_str
        assert "overlay=10:10" in filter_str
    
    def test_validate_success(self, mock_logo_file):
        """Test validation with existing logo file."""
        from filters.video_filters import LogoOverlayFilter
        
        filter_obj = LogoOverlayFilter(mock_logo_file)
        assert filter_obj.validate() is True
    
    def test_validate_file_not_found(self):
        """Test validation with non-existent logo file."""
        from filters.video_filters import LogoOverlayFilter
        
        filter_obj = LogoOverlayFilter("/nonexistent/logo.png")
        assert filter_obj.validate() is False
    
    def test_validate_invalid_opacity(self, mock_logo_file):
        """Test validation with invalid opacity."""
        from filters.video_filters import LogoOverlayFilter
        
        filter_obj = LogoOverlayFilter(mock_logo_file, opacity=1.5)
        assert filter_obj.validate() is False
        
        filter_obj = LogoOverlayFilter(mock_logo_file, opacity=-0.5)
        assert filter_obj.validate() is False


class TestAnimatedLogoFilter:
    """Test AnimatedLogoFilter class."""
    
    def test_build_filter_string(self, mock_logo_file):
        """Test building animated logo filter string."""
        from filters.video_filters import AnimatedLogoFilter
        
        filter_obj = AnimatedLogoFilter(mock_logo_file)
        filter_str = filter_obj.build_filter_string()
        
        assert "setpts=PTS-STARTPTS" in filter_str
        assert "overlay=" in filter_str
        assert "sin(" in filter_str
    
    def test_validate_success(self, mock_logo_file):
        """Test validation with existing logo file."""
        from filters.video_filters import AnimatedLogoFilter
        
        filter_obj = AnimatedLogoFilter(mock_logo_file)
        assert filter_obj.validate() is True
    
    def test_validate_file_not_found(self):
        """Test validation with non-existent logo file."""
        from filters.video_filters import AnimatedLogoFilter
        
        filter_obj = AnimatedLogoFilter("/nonexistent/logo.png")
        assert filter_obj.validate() is False
    
    def test_custom_position(self, mock_logo_file):
        """Test custom logo position."""
        from filters.video_filters import AnimatedLogoFilter
        
        filter_obj = AnimatedLogoFilter(
            mock_logo_file,
            x="main_w-overlay_w",
            y="main_h-overlay_h"
        )
        filter_str = filter_obj.build_filter_string()
        
        assert "main_w-overlay_w" in filter_str
        assert "main_h-overlay_h" in filter_str


class TestFilterChain:
    """Test FilterChain class."""
    
    def test_empty_chain(self):
        """Test empty filter chain."""
        from filters.video_filters import FilterChain
        
        chain = FilterChain()
        assert chain.build_filter_string() == ""
        assert chain.validate() is True
    
    def test_add_filter(self, mock_logo_file):
        """Test adding filters to chain."""
        from filters.video_filters import FilterChain, ScaleFilter, FormatFilter
        
        chain = FilterChain()
        chain.add_filter(ScaleFilter(1920, 1080))
        chain.add_filter(FormatFilter("yuv420p"))
        
        assert len(chain.filters) == 2
        assert chain.validate() is True
    
    def test_add_invalid_filter(self):
        """Test adding invalid filter to chain."""
        from filters.video_filters import FilterChain, ScaleFilter
        
        chain = FilterChain()
        
        with pytest.raises(ValueError):
            chain.add_filter(ScaleFilter(0, 1080))  # Invalid scale
    
    def test_build_filter_string(self, mock_logo_file):
        """Test building combined filter string."""
        from filters.video_filters import FilterChain, ScaleFilter, FormatFilter
        
        chain = FilterChain()
        chain.add_filter(ScaleFilter(1920, 1080))
        chain.add_filter(FormatFilter("yuv420p"))
        
        filter_str = chain.build_filter_string()
        
        assert "scale=1920:1080" in filter_str
        assert "format=yuv420p" in filter_str
    
    def test_validate_all_valid(self, mock_logo_file):
        """Test validation with all valid filters."""
        from filters.video_filters import FilterChain, ScaleFilter, FormatFilter
        
        chain = FilterChain()
        chain.add_filter(ScaleFilter(1920, 1080))
        chain.add_filter(FormatFilter("yuv420p"))
        
        assert chain.validate() is True
    
    def test_validate_contains_invalid(self):
        """Test validation chain with invalid filter."""
        from filters.video_filters import FilterChain, ScaleFilter, FormatFilter
        
        # Directly add invalid filter (bypass validation)
        chain = FilterChain()
        chain.filters = [ScaleFilter(0, 1080)]  # Invalid
        
        assert chain.validate() is False
    
    def test_complex_chain(self, mock_logo_file):
        """Test complex filter chain."""
        from filters.video_filters import (
            FilterChain, ScaleFilter, FormatFilter, LogoOverlayFilter
        )
        
        chain = FilterChain()
        chain.add_filter(ScaleFilter(1280, -1))
        chain.add_filter(FormatFilter("yuv420p"))
        chain.add_filter(LogoOverlayFilter(mock_logo_file, x=10, y=10))
        
        assert len(chain.filters) == 3
        assert chain.validate() is True
        
        filter_str = chain.build_filter_string()
        assert "scale=1280:-1" in filter_str
        assert "format=yuv420p" in filter_str
        assert "movie=" in filter_str


class TestFilterIntegration:
    """Integration tests for filters."""
    
    def test_scale_and_format_chain(self):
        """Test combining scale and format filters."""
        from filters.video_filters import FilterChain, ScaleFilter, FormatFilter
        
        chain = FilterChain()
        chain.add_filter(ScaleFilter(1920, 1080))
        chain.add_filter(FormatFilter("yuv420p"))
        
        filter_str = chain.build_filter_string()
        
        # Verify order is preserved
        assert filter_str.index("scale") < filter_str.index("format")
    
    def test_multiple_scale_filters(self):
        """Test that multiple scale filters can be added."""
        from filters.video_filters import FilterChain, ScaleFilter
        
        chain = FilterChain()
        chain.add_filter(ScaleFilter(1920, 1080))
        chain.add_filter(ScaleFilter(1280, 720))
        
        assert len(chain.filters) == 2
    
    def test_filter_reusability(self):
        """Test that filters can be reused in multiple chains."""
        from filters.video_filters import FilterChain, ScaleFilter
        
        scale_filter = ScaleFilter(1920, 1080)
        
        chain1 = FilterChain()
        chain1.add_filter(scale_filter)
        
        chain2 = FilterChain()
        chain2.add_filter(scale_filter)
        
        assert len(chain1.filters) == 1
        assert len(chain2.filters) == 1
