import torch
import numpy as np
from .audio_segmenter import segment_audio

class AudioSegmenterNode:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "audio": ("AUDIO",),
                "max_length_s": ("INT", {
                    "default": 10, "min": 1, "max": 3600, "step": 1
                }),
                "silence_thresh_db": ("INT", {
                    "default": -40, "min": -100, "max": 0, "step": 1
                }),
            }
        }

    RETURN_TYPES = ("*", "INT",)
    RETURN_NAMES = ("audio_list", "count",)
    FUNCTION = "segment"
    CATEGORY = "Audio/Segmentation"

    def segment(self, audio, max_length_s, silence_thresh_db):
        waveform = audio["waveform"]
        sample_rate = audio["sample_rate"]

        if waveform.device.type != 'cpu':
            waveform = waveform.to('cpu')

        waveform_single = waveform[0]
        waveform_np = waveform_single.numpy()
        waveform_int16 = (waveform_np * 32767).astype(np.int16)
        
        channels = waveform_int16.shape[0]
        # Transpose to interleave channels for pydub
        audio_data = waveform_int16.T.tobytes()

        chunks = segment_audio(
            audio_data=audio_data,
            frame_rate=sample_rate,
            channels=channels,
            max_length_s=max_length_s,
            silence_thresh_db=silence_thresh_db
        )

        if not chunks:
            return ([], 0)

        audio_list = []
        for chunk in chunks:
            chunk_np = np.array(chunk.get_array_of_samples())
            
            if chunk.channels > 1:
                chunk_np = chunk_np.reshape((-1, chunk.channels)).T
            else:
                chunk_np = chunk_np.reshape((1, -1))

            chunk_tensor = torch.from_numpy(chunk_np.astype(np.float32) / 32767.0)
            
            # 每个音频片段都是一个独立的 AUDIO 对象 (batch size 1)
            audio_list.append({
                "waveform": chunk_tensor.unsqueeze(0),
                "sample_rate": sample_rate
            })
        
        return (audio_list, len(audio_list))

class SelectAudioFromList:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "audio_list": ("*",),
                "index": ("INT", {"default": 0, "min": 0, "step": 1}),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    FUNCTION = "select_audio"
    CATEGORY = "Audio/Segmentation"

    def select_audio(self, audio_list, index):
        if not audio_list or index >= len(audio_list):
            # 如果列表为空或索引越界，返回一个空的音频对象
            sample_rate = 44100  # Fallback sample rate
            if audio_list:
                sample_rate = audio_list[0].get("sample_rate", sample_rate)
            empty_waveform = torch.zeros((1, 1, 1))
            return ({"waveform": empty_waveform, "sample_rate": sample_rate},)
        
        return (audio_list[index],)

class AudioListToBatch:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "audio_list": ("*",),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    FUNCTION = "convert_to_batch"
    CATEGORY = "Audio/Segmentation"

    def convert_to_batch(self, audio_list):
        if not audio_list:
            empty_waveform = torch.zeros((1, 1, 1))
            return ({"waveform": empty_waveform, "sample_rate": 44100},)

        waveforms = [item["waveform"] for item in audio_list]
        sample_rate = audio_list[0]["sample_rate"]

        # 确保所有 waveform 的 batch size 都是 1
        waveforms = [w[0] for w in waveforms]

        max_samples = max(t.shape[1] for t in waveforms)
        
        padded_tensors = []
        for t in waveforms:
            padding_needed = max_samples - t.shape[1]
            if padding_needed > 0:
                padded_tensor = torch.nn.functional.pad(t, (0, padding_needed))
                padded_tensors.append(padded_tensor)
            else:
                padded_tensors.append(t)

        batched_waveform = torch.stack(padded_tensors, dim=0)

        return ({"waveform": batched_waveform, "sample_rate": sample_rate},)
