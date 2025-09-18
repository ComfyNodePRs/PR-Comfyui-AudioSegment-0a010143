"""
ComfyUI-AudioSegment
"""

from .nodes import AudioSegmenterNode, SelectAudioFromList, AudioListToBatch

NODE_CLASS_MAPPINGS = {
    "AudioSegmenter": AudioSegmenterNode,
    "SelectAudioFromList": SelectAudioFromList,
    "AudioListToBatch": AudioListToBatch,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "AudioSegmenter": "Audio Segmenter",
    "SelectAudioFromList": "Select Audio From List",
    "AudioListToBatch": "Audio List to Batch",
}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']
