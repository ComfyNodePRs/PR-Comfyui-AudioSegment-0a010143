# ComfyUI 音频分割插件 (ComfyUI-AudioSegment)

这是一个为 ComfyUI 设计的自定义节点套件，用于高级音频处理。它允许用户将一个长的音频文件，根据静音位置和设定的最大时长，智能地分割成多个较短的音频片段列表，并提供了灵活的方式来处理这些片段。

## 功能

此插件套件包含三个协同工作的节点：

### 1. Audio Segmenter (音频分割器)
这是核心节点，负责将音频分割成一个片段列表。

-   **输入**:
    -   `audio`: 原始的 ComfyUI 音频对象。
    -   `max_length_s`: 每个输出片段的最大长度（单位：秒）。
    -   `silence_thresh_db`: 静音阈值（单位：分贝）。低于此音量的部分被视作静音。
-   **输出**:
    -   `audio_list`: 一个包含多个独立音频片段的列表。
    -   `count`: 列表中音频片段的数量。

### 2. Select Audio From List (从列表中选择音频)
这个节点允许你从 `Audio Segmenter` 生成的列表中选择一个特定的音频片段进行后续处理。

-   **输入**:
    -   `audio_list`: 从 `Audio Segmenter` 输出的音频列表。
    -   `index`: 要选择的音频片段在列表中的索引（从 0 开始）。
-   **输出**:
    -   `AUDIO`: 列表中指定索引位置的单个音频片段。

### 3. Audio List to Batch (列表转批处理)
这个节点将一个音频列表转换回 ComfyUI 标准的批处理（batch）音频格式，方便与其他需要批处理输入的节点（如 ASR 模型）兼容。

-   **输入**:
    -   `audio_list`: 从 `Audio Segmenter` 输出的音频列表。
-   **输出**:
    -   `AUDIO`: 一个包含列表中所有音频片段的批处理音频对象。所有片段会被自动填充（padding）到与最长片段相同的长度。

## 安装方法

1.  **导航到 `custom_nodes` 目录**:
    打开终端，进入你的 ComfyUI 安装目录下的 `custom_nodes` 文件夹。
    ```bash
    cd path/to/ComfyUI/custom_nodes/
    ```

2.  **克隆仓库**:
    将本仓库克隆到 `custom_nodes` 目录下。
    ```bash
    git clone git@gitee.com:dreamidea/comfyui-audio-segment.git
    ```

3.  **安装依赖**:
    进入插件目录，然后使用 ComfyUI 环境下的 `pip` 安装所需的依赖库。
    ```bash
    cd comfyui-audio-segment
    pip install -r requirements.txt
    ```
    *(注意: 如果你的 ComfyUI 是通过虚拟环境（如 venv 或 conda）运行的，请确保先激活该环境。)*

4.  **重启 ComfyUI**:
    完全关闭并重新启动 ComfyUI。之后你就可以在 "Audio/Segmentation" 类别下找到这三个新节点了。

## 实现原理

插件的核心分割逻辑位于 `audio_segmenter.py` 文件中，主要依赖 `pydub` 库实现。

1.  **静音检测与初次分割**:
    脚本首先使用 `pydub.silence.split_on_silence` 函数，根据用户设定的静音分贝阈值 (`silence_thresh_db`) 和一个内置的最小静音时长，将完整的音频流分割成多个初步的音频片段。

2.  **智能合并**:
    为了使输出的片段长度尽可能接近用户设定的最大值 (`max_length_s`)，脚本会遍历这些初步片段。它会不断地将相邻的短片段合并在一起，直到再合并下一个片段就会超出最大长度为止。此时，当前合并好的长片段被保存，并开始一个新的合并过程。

3.  **处理超长片段**:
    如果在静音分割后，某个单独的片段本身就超过了最大长度（例如，一段很长的连续语音），脚本会将其强制分割成符合最大长度要求的多段。

4.  **数据格式转换**:
    在 `nodes.py` 中，插件负责处理 ComfyUI 的音频张量（PyTorch Tensor）与 `pydub` 所需的原始字节数据之间的转换。特别地，它能正确处理多通道音频（如立体声），通过转置（transpose）操作将 PyTorch 的**平面（planar）**数据格式转换为 `pydub` 所需的**交错（interleaved）**格式，从而避免了音频失真或变速的问题。
