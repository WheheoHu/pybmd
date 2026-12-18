import base64
from enum import Enum
from typing import Any, ClassVar, Literal
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_serializer,
    model_validator,
    SerializerFunctionWrapHandler,
)
from pybmd._init_bmd import _resolve_object as _resolve

if not _resolve:
    raise ImportError("DaVinci Resolve object is not initialized.")


class FlatPass(Enum):
    """Flat pass modes accepted by ``RenderSetting.FlatPass`` (DR 21.2.1+)."""

    OFF = _resolve.FLAT_PASS_OFF
    WITH_CLIP_SETTINGS = _resolve.FLAT_PASS_WITH_CLIP_SETTINGS
    ALWAYS_ON = _resolve.FLAT_PASS_ALWAYS_ON


# Private alias so ``RenderSetting.FlatPass`` and ``RenderJobInfo.FlatPass`` do not
# shadow the ``FlatPass`` enum inside their own class bodies.
_FlatPass = FlatPass


class RenderSetting(BaseModel):
    """RenderSetting Object to store render setting.

    All fields are optional. Only fields explicitly set by the user are forwarded
    to DaVinci Resolve (see ``Project.set_render_settings``); unset fields keep
    their current value in DR. No preset defaults are baked into the model.
    """

    model_config = ConfigDict(use_enum_values=True)

    TargetDir: str | None = Field(
        default=None, description="Target directory for rendered output"
    )
    CustomName: str | None = Field(
        default=None, description="Custom name for the rendered file"
    )

    SelectAllFrames: bool | None = Field(
        default=None, description="Whether to render all frames or use MarkIn/MarkOut"
    )
    MarkIn: int | None = Field(
        default=None, ge=0, description="Start frame for rendering"
    )
    MarkOut: int | None = Field(
        default=None, ge=0, description="End frame for rendering"
    )

    UseUniqueFilenames: bool | None = Field(
        default=None, description="Enable unique filenames"
    )
    UniqueFilenameStyle: Literal[0, 1] | None = Field(
        default=None,
        description="Filename uniqueness style: 0 for prefix, 1 for suffix",
    )
    ExportVideo: bool | None = Field(
        default=None, description="Whether to export video"
    )
    ExportAudio: bool | None = Field(
        default=None, description="Whether to export audio"
    )
    FormatWidth: int | None = Field(
        default=None, gt=0, description="Output video width in pixels"
    )
    FormatHeight: int | None = Field(
        default=None, gt=0, description="Output video height in pixels"
    )
    FrameRate: float | None = Field(
        default=None, gt=0, description="Output video frame rate"
    )

    PixelAspectRatio: str | None = Field(
        default=None,
        description='Pixel aspect ratio (SD: "16_9" or "4_3", other: "square" or "cinemascope")',
    )

    VideoQuality: int | Literal["Least", "Low", "Medium", "High", "Best"] | None = (
        Field(
            default=None,
            description="Video quality: 0 for automatic, 1+ for bit rate, or quality level string",
        )
    )

    AudioFormat: str | None = Field(
        default=None,
        description='Audio format, e.g. "mp3" (only if ExportVideo is False)',
    )
    AudioCodec: str | None = Field(default=None, description="Audio codec to use")
    AudioBitDepth: int | None = Field(
        default=None, gt=0, description="Audio bit depth in bits"
    )
    AudioSampleRate: int | None = Field(
        default=None, gt=0, description="Audio sample rate in Hz"
    )

    ColorSpaceTag: str | None = Field(
        default=None,
        description="Color space tag (e.g., 'Same as Project', 'AstroDesign')",
    )

    GammaTag: str | None = Field(
        default=None,
        description="Gamma tag (e.g., 'Same as Project', 'ACEScct')",
    )
    ExportAlpha: bool | None = Field(
        default=None, description="Whether to export alpha channel"
    )

    EncodingProfile: str | None = Field(
        default=None,
        description="Encoding profile (e.g., 'Main10'). Only for H.264 and H.265",
    )

    MultiPassEncode: bool | None = Field(
        default=None, description="Whether to use multi-pass encoding. Only for H.264"
    )

    AlphaMode: Literal[0, 1] | None = Field(
        default=None,
        description="Alpha mode: 0 for Premultiplied, 1 for Straight. Only if ExportAlpha is True",
    )

    NetworkOptimization: bool | None = Field(
        default=None,
        description="Network optimization. Only supported by QuickTime and MP4 formats",
    )

    ExportSubtitle: bool | None = Field(
        default=None,
        description="Whether to export subtitles (DaVinci Resolve 20.2.0+)",
    )

    SubtitleFormat: Literal["BurnIn", "EmbeddedCaptions", "SeparateFile"] | None = (
        Field(default=None, description="Subtitle format type")
    )

    ClipStartFrame: int | None = Field(
        default=None,
        ge=0,
        description="Start frame number of the rendered clip, when rendering individual clips",
    )

    TimelineStartTimecode: str | None = Field(
        default=None,
        description='Start timecode of the rendered timeline, e.g. "01:00:00:00"',
    )

    ReplaceExistingFilesInPlace: bool | None = Field(
        default=None,
        description="Whether to overwrite existing files in place instead of creating unique names",
    )

    UseFullExtents: bool | None = Field(
        default=None,
        description="Render the full extents of each clip, ignoring its trimmed in/out points "
        "(DaVinci Resolve 21.0.4+)",
    )

    AddFrameHandles: int | None = Field(
        default=None,
        ge=0,
        description="Number of extra frames rendered before and after each clip "
        "(DaVinci Resolve 21.0.4+)",
    )

    DataBurnIn: str | None = Field(
        default=None,
        description='Data burn-in preset name to apply to the render, or "" for none '
        "(DaVinci Resolve 21.0.4+)",
    )

    RenderAtSourceResolution: bool | None = Field(
        default=None,
        description="Render at source resolution (Individual clips render mode with "
        "video export only) (DaVinci Resolve 21.2.1+)",
    )

    DisableSizingAndBlankingOutput: bool | None = Field(
        default=None,
        description="Disable sizing and blanking output (DaVinci Resolve 21.2.1+)",
    )

    FlatPass: _FlatPass | int | float | None = Field(
        default=None,
        description="Flat pass mode: FlatPass.OFF, FlatPass.WITH_CLIP_SETTINGS or "
        "FlatPass.ALWAYS_ON (DaVinci Resolve 21.2.1+)",
    )

    @field_validator("VideoQuality")
    @classmethod
    def validate_video_quality(cls, v: Any) -> Any:
        """Validate VideoQuality value."""
        if v is None:
            return v
        if isinstance(v, int) and v < 0:
            raise ValueError("VideoQuality integer value must be >= 0")
        if isinstance(v, str) and v not in ["Least", "Low", "Medium", "High", "Best"]:
            raise ValueError(
                "VideoQuality string must be one of: Least, Low, Medium, High, Best"
            )
        return v

    @field_validator("MarkOut")
    @classmethod
    def validate_mark_out(cls, v: int | None, info) -> int | None:
        """Validate that MarkOut is >= MarkIn when both provided."""
        if v is None:
            return v
        mark_in = info.data.get("MarkIn")
        if mark_in is not None and v > 0 and v < mark_in:
            raise ValueError("MarkOut must be >= MarkIn")
        return v


class BaseIndexSetting(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    _field_to_index: ClassVar[dict[str, Enum]]

    @model_serializer(mode="wrap")
    def ser_model(self, handler: SerializerFunctionWrapHandler) -> dict[float, Any]:
        data = handler(self)
        # Fields left at None are not sent, so optional settings added in newer
        # DaVinci Resolve versions never reach an older version that lacks the key.
        return {
            self._field_to_index[field_name].value: (
                value.value if isinstance(value, Enum) else value
            )
            for field_name, value in data.items()
            if value is not None
        }


class CloudSyncMode(Enum):
    NONE = _resolve.CLOUD_SYNC_NONE
    PROXY_ONLY = _resolve.CLOUD_SYNC_PROXY_ONLY
    PROXY_AND_ORIG = _resolve.CLOUD_SYNC_PROXY_AND_ORIG


class CloudProjectSettingIndex(Enum):
    """Docstring for CloudProjectSettingEnum."""

    PROJECT_NAME = _resolve.CLOUD_SETTING_PROJECT_NAME
    PROJECT_MEDIA_PATH = _resolve.CLOUD_SETTING_PROJECT_MEDIA_PATH
    IS_COLLAB = _resolve.CLOUD_SETTING_IS_COLLAB
    SYNC_MODE = _resolve.CLOUD_SETTING_SYNC_MODE
    IS_CAMERA_ACCESS = _resolve.CLOUD_SETTING_IS_CAMERA_ACCESS


class CloudProjectsSetting(BaseIndexSetting):
    project_name: str = ""
    project_media_path: str = ""
    is_collab: bool = False
    sync_mode: CloudSyncMode = CloudSyncMode.PROXY_ONLY
    is_camera_access: bool = False

    model_config = ConfigDict(use_enum_values=True)

    _field_to_index: ClassVar[dict[str, CloudProjectSettingIndex]] = {
        "project_name": CloudProjectSettingIndex.PROJECT_NAME,
        "project_media_path": CloudProjectSettingIndex.PROJECT_MEDIA_PATH,
        "is_collab": CloudProjectSettingIndex.IS_COLLAB,
        "sync_mode": CloudProjectSettingIndex.SYNC_MODE,
        "is_camera_access": CloudProjectSettingIndex.IS_CAMERA_ACCESS,
    }


class LanguageID(Enum):
    """Docstring for LanguageID."""

    AUTO = _resolve.AUTO_CAPTION_AUTO
    DANISH = _resolve.AUTO_CAPTION_DANISH
    DUTCH = _resolve.AUTO_CAPTION_DUTCH
    ENGLISH = _resolve.AUTO_CAPTION_ENGLISH
    FRENCH = _resolve.AUTO_CAPTION_FRENCH
    GERMAN = _resolve.AUTO_CAPTION_GERMAN
    ITALIAN = _resolve.AUTO_CAPTION_ITALIAN
    JAPANESE = _resolve.AUTO_CAPTION_JAPANESE
    KOREAN = _resolve.AUTO_CAPTION_KOREAN
    MANDARIN_SIMPLIFIED = _resolve.AUTO_CAPTION_MANDARIN_SIMPLIFIED
    MANDARIN_TRADITIONAL = _resolve.AUTO_CAPTION_MANDARIN_TRADITIONAL
    NORWEGIAN = _resolve.AUTO_CAPTION_NORWEGIAN
    PORTUGUESE = _resolve.AUTO_CAPTION_PORTUGUESE
    RUSSIAN = _resolve.AUTO_CAPTION_RUSSIAN
    SPANISH = _resolve.AUTO_CAPTION_SPANISH
    SWEDISH = _resolve.AUTO_CAPTION_SWEDISH

    # Languages of the built-in model that pybmd had not listed yet
    FINNISH = _resolve.AUTO_CAPTION_FINNISH
    HINDI = _resolve.AUTO_CAPTION_HINDI
    INDONESIAN = _resolve.AUTO_CAPTION_INDONESIAN
    MALAY = _resolve.AUTO_CAPTION_MALAY
    POLISH = _resolve.AUTO_CAPTION_POLISH
    ROMANIAN = _resolve.AUTO_CAPTION_ROMANIAN
    TURKISH = _resolve.AUTO_CAPTION_TURKISH
    VIETNAMESE = _resolve.AUTO_CAPTION_VIETNAMESE
    TAMIL = _resolve.AUTO_CAPTION_TAMIL
    THAI = _resolve.AUTO_CAPTION_THAI

    # Extended languages (DR 21.1.2). These need
    # ``AutoCaptionSettings.subtitle_extended_language_support=True`` and the extended
    # language models installed through the Extras Download Manager.
    AFRIKAANS = _resolve.AUTO_CAPTION_AFRIKAANS
    ARABIC = _resolve.AUTO_CAPTION_ARABIC
    ARMENIAN = _resolve.AUTO_CAPTION_ARMENIAN
    AZERBAIJANI = _resolve.AUTO_CAPTION_AZERBAIJANI
    BELARUSIAN = _resolve.AUTO_CAPTION_BELARUSIAN
    BOSNIAN = _resolve.AUTO_CAPTION_BOSNIAN
    BULGARIAN = _resolve.AUTO_CAPTION_BULGARIAN
    CANTONESE = _resolve.AUTO_CAPTION_CANTONESE
    CATALAN = _resolve.AUTO_CAPTION_CATALAN
    CROATIAN = _resolve.AUTO_CAPTION_CROATIAN
    CZECH = _resolve.AUTO_CAPTION_CZECH
    ESTONIAN = _resolve.AUTO_CAPTION_ESTONIAN
    GALICIAN = _resolve.AUTO_CAPTION_GALICIAN
    GREEK = _resolve.AUTO_CAPTION_GREEK
    HEBREW = _resolve.AUTO_CAPTION_HEBREW
    HUNGARIAN = _resolve.AUTO_CAPTION_HUNGARIAN
    ICELANDIC = _resolve.AUTO_CAPTION_ICELANDIC
    KANNADA = _resolve.AUTO_CAPTION_KANNADA
    KAZAKH = _resolve.AUTO_CAPTION_KAZAKH
    LATVIAN = _resolve.AUTO_CAPTION_LATVIAN
    LITHUANIAN = _resolve.AUTO_CAPTION_LITHUANIAN
    MACEDONIAN = _resolve.AUTO_CAPTION_MACEDONIAN
    MAORI = _resolve.AUTO_CAPTION_MAORI
    MARATHI = _resolve.AUTO_CAPTION_MARATHI
    MYANMAR = _resolve.AUTO_CAPTION_MYANMAR
    NEPALI = _resolve.AUTO_CAPTION_NEPALI
    PERSIAN = _resolve.AUTO_CAPTION_PERSIAN
    SERBIAN = _resolve.AUTO_CAPTION_SERBIAN
    SLOVAK = _resolve.AUTO_CAPTION_SLOVAK
    SLOVENIAN = _resolve.AUTO_CAPTION_SLOVENIAN
    SWAHILI = _resolve.AUTO_CAPTION_SWAHILI
    TAGALOG = _resolve.AUTO_CAPTION_TAGALOG
    UKRAINIAN = _resolve.AUTO_CAPTION_UKRAINIAN
    URDU = _resolve.AUTO_CAPTION_URDU
    WELSH = _resolve.AUTO_CAPTION_WELSH


#######################################
# AUTO CAPTION SETTINGS


class PresetType(Enum):
    SUBTITLE_DEFAULT = _resolve.AUTO_CAPTION_SUBTITLE_DEFAULT
    TELETEXT = _resolve.AUTO_CAPTION_TELETEXT
    NETFLIX = _resolve.AUTO_CAPTION_NETFLIX


class LineBreakTypes(Enum):
    LINE_SINGLE = _resolve.AUTO_CAPTION_LINE_SINGLE
    # The constant is AUTO_CAPTION_LINE_DOUBLE. pybmd used to read the misspelt
    # AUPTO_CAPTION_LINE_DOUBLE, which DaVinci Resolve does not define, so LINE_DOUBLE
    # was None and silently aliased nothing useful.
    LINE_DOUBLE = _resolve.AUTO_CAPTION_LINE_DOUBLE


class AutoCaptionSettingsIndex(Enum):
    LANGUAGE = _resolve.SUBTITLE_LANGUAGE
    CAPTION_PRESET = _resolve.SUBTITLE_CAPTION_PRESET
    CHARS_PER_LINE = _resolve.SUBTITLE_CHARS_PER_LINE
    LINE_BREAK = _resolve.SUBTITLE_LINE_BREAK
    GAP = _resolve.SUBTITLE_GAP
    # Add at DR 21.1.2
    EXTENDED_LANGUAGE_SUPPORT = _resolve.SUBTITLE_EXTENDED_LANGUAGE_SUPPORT


class AutoCaptionSettings(BaseIndexSetting):
    subtitle_language: LanguageID = LanguageID.AUTO
    subtitle_caption_preset: PresetType = PresetType.SUBTITLE_DEFAULT
    subtitle_chars_per_line: int = 42
    subtitle_line_break: LineBreakTypes = LineBreakTypes.LINE_SINGLE
    subtitle_gap: int = 0
    subtitle_extended_language_support: bool | None = Field(
        default=None,
        description="Use the extended language models, required for the extended "
        "LanguageID members (DR 21.1.2+). Fails if those models are not installed. "
        "Not sent when None",
    )
    _field_to_index: ClassVar[dict[str, AutoCaptionSettingsIndex]] = {
        "subtitle_language": AutoCaptionSettingsIndex.LANGUAGE,
        "subtitle_caption_preset": AutoCaptionSettingsIndex.CAPTION_PRESET,
        "subtitle_chars_per_line": AutoCaptionSettingsIndex.CHARS_PER_LINE,
        "subtitle_line_break": AutoCaptionSettingsIndex.LINE_BREAK,
        "subtitle_gap": AutoCaptionSettingsIndex.GAP,
        "subtitle_extended_language_support": AutoCaptionSettingsIndex.EXTENDED_LANGUAGE_SUPPORT,
    }


class KeyframeMode(Enum):
    """Docstring for KeyframeModeInformation."""

    KEYFRAME_MODE_ALL = 0
    KEYFRAME_MODE_COLOR = 1
    KEYFRAME_MODE_SIZING = 2


###################################
# Project and Clip properties


class CloudSyncState(Enum):
    """Docstring for CloudSyncState."""

    CLOUD_SYNC_DEFAULT = -1
    CLOUD_SYNC_DOWNLOAD_IN_QUEUE = 0
    CLOUD_SYNC_DOWNLOAD_IN_PROGRESS = 1
    CLOUD_SYNC_DOWNLOAD_SUCCESS = 2
    CLOUD_SYNC_DOWNLOAD_FAIL = 3
    CLOUD_SYNC_DOWNLOAD_NOT_FOUND = 4

    CLOUD_SYNC_UPLOAD_IN_QUEUE = 5
    CLOUD_SYNC_UPLOAD_IN_PROGRESS = 6
    CLOUD_SYNC_UPLOAD_SUCCESS = 7
    CLOUD_SYNC_UPLOAD_FAIL = 8
    CLOUD_SYNC_UPLOAD_NOT_FOUND = 9

    ## Add at DR 19.0.1
    CLOUD_SYNC_SUCCESS = 10


#################################
# Audio Sync Settings


class AudioSyncMode(Enum):
    AUDIO_SYNC_WAVEFORM = _resolve.AUDIO_SYNC_WAVEFORM
    AUDIO_SYNC_TIMECODE = _resolve.AUDIO_SYNC_TIMECODE
    AUDIO_SYNC_IN = _resolve.AUDIO_SYNC_IN
    AUDIO_SYNC_OUT = _resolve.AUDIO_SYNC_OUT
    AUDIO_SYNC_MARKER = _resolve.AUDIO_SYNC_MARKER


class AudioSyncChannel(Enum):
    AUDIO_SYNC_CHANNEL_AUTOMATIC = _resolve.AUDIO_SYNC_CHANNEL_AUTOMATIC
    AUDIO_SYNC_CHANNEL_MIX = _resolve.AUDIO_SYNC_CHANNEL_MIX


class AudioSyncSettingIndex(Enum):
    AUDIO_SYNC_MODE = _resolve.AUDIO_SYNC_MODE
    AUDIO_SYNC_CHANNEL_NUMBER = _resolve.AUDIO_SYNC_CHANNEL_NUMBER
    AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO = _resolve.AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO
    AUDIO_SYNC_RETAIN_VIDEO_METADATA = _resolve.AUDIO_SYNC_RETAIN_VIDEO_METADATA


class AudioSyncSetting(BaseIndexSetting):
    _audioSyncMode: AudioSyncMode = AudioSyncMode.AUDIO_SYNC_TIMECODE
    _channelNumber: int = 1
    _retainEmbeddedAudio: bool = False
    _retainVideoMetadata: bool = False
    _field_to_index: ClassVar[dict[str, AudioSyncSettingIndex]] = {
        "_audioSyncMode": AudioSyncSettingIndex.AUDIO_SYNC_MODE,
        "_channelNumber": AudioSyncSettingIndex.AUDIO_SYNC_CHANNEL_NUMBER,
        "_retainEmbeddedAudio": AudioSyncSettingIndex.AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO,
        "_retainVideoMetadata": AudioSyncSettingIndex.AUDIO_SYNC_RETAIN_VIDEO_METADATA,
    }


###################################
# Speech Generation Settings (DR 21.0.2)


class SpeechGenerationSettings(BaseModel):
    """Settings for ``Project.generate_speech``.

    String-keyed dictionary forwarded to DaVinci Resolve. All fields are optional;
    only fields explicitly set are sent (use ``model_dump(exclude_none=True)``).
    """

    TextInput: str | None = Field(
        default=None, description="Text to synthesize (max 350 chars)"
    )
    VoiceModel: str | None = Field(
        default=None,
        description='Voice model, e.g. "Female 1", "Male 1", "Custom Voice"',
    )
    CustomVoiceFile: str | None = Field(
        default=None, description="Full path of the custom voice file"
    )
    Speed: int | None = Field(default=None, description="Speech speed")
    Variation: int | None = Field(default=None, description="Speech variation")
    Pitch: int | None = Field(default=None, description="Speech pitch")
    GenerationID: int | None = Field(default=None, description="Generation identifier")
    Filename: str | None = Field(default=None, description="Output file name")
    AddToTimeline: bool | None = Field(
        default=None, description="Whether to add the generated clip to the timeline"
    )
    AudioTrack: int | None = Field(
        default=None, description="Audio track index to place the clip on"
    )


###################################
# Motion Deblur Settings (DR 21.0.2)


class MotionDeblurSettings(BaseModel):
    """Settings (``deblurOption``) for ``MediaPoolItem.remove_motion_blur`` and
    ``Folder.remove_motion_blur``.

    String-keyed dictionary forwarded to DaVinci Resolve. All fields are optional;
    only fields explicitly set are sent (use ``model_dump(exclude_none=True)``).
    """

    FileName: str | None = Field(default=None, description="Output file name")
    Format: str | None = Field(
        default=None, description='Container format, e.g. "mov", "mp4"'
    )
    Codec: str | None = Field(
        default=None, description='Codec, e.g. "H264", "ProRes422"'
    )
    EncodingProfile: str | None = Field(
        default=None,
        description='Encoding profile, e.g. "Main10". Only for H.264 and H.265',
    )
    UseExtremeMode: bool | None = Field(default=None, description="Use extreme mode")
    UseMarkInMarkOut: bool | None = Field(
        default=None, description="Only process between mark in and mark out"
    )
    RenderAtSourceRes: bool | None = Field(
        default=None, description="Render at source resolution"
    )
    UseMoreGpuMemory: bool | None = Field(
        default=None, description="Allow using more GPU memory"
    )
    Encoder: str | None = Field(
        default=None, description="Encoder (Native or MainConcept). Only for H.265"
    )


###################################
# Marker Color (DR 21.0.2)


class MarkerColor(Enum):
    """Marker color constants used by ``analyze_for_slate``."""

    BLUE = _resolve.MARKER_BLUE
    CYAN = _resolve.MARKER_CYAN
    GREEN = _resolve.MARKER_GREEN
    YELLOW = _resolve.MARKER_YELLOW
    RED = _resolve.MARKER_RED
    PINK = _resolve.MARKER_PINK
    PURPLE = _resolve.MARKER_PURPLE
    FUCHSIA = _resolve.MARKER_FUCHSIA
    ROSE = _resolve.MARKER_ROSE
    LAVENDER = _resolve.MARKER_LAVENDER
    SKY = _resolve.MARKER_SKY
    MINT = _resolve.MARKER_MINT
    LEMON = _resolve.MARKER_LEMON
    SAND = _resolve.MARKER_SAND
    COCOA = _resolve.MARKER_COCOA
    CREAM = _resolve.MARKER_CREAM


###################################
# Clone Tool Settings (DR 21.1.0)


class CloneChecksumType(Enum):
    """Checksum types accepted by ``CloneToolSettings.ChecksumType``."""

    NONE = _resolve.CLONE_CHECKSUM_TYPE_NONE
    FILESIZE = _resolve.CLONE_CHECKSUM_TYPE_FILESIZE
    CRC32 = _resolve.CLONE_CHECKSUM_TYPE_CRC32
    MD5 = _resolve.CLONE_CHECKSUM_TYPE_MD5
    SHA256 = _resolve.CLONE_CHECKSUM_TYPE_SHA256
    SHA512 = _resolve.CLONE_CHECKSUM_TYPE_SHA512
    XXH_64 = _resolve.CLONE_CHECKSUM_TYPE_XXH_64


class CloneToolSettings(BaseModel):
    """Settings (``cloneToolSettings``) for ``MediaStorage.set_clone_tool_settings``.

    These settings apply to subsequent ``MediaStorage.start_clone_media`` calls and to
    the Clone Tool in the UI. All fields are optional; only fields explicitly set are
    sent (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    PreserveFolderName: bool | None = Field(
        default=None, description="Preserve the source folder name (default: False)"
    )
    ChecksumType: CloneChecksumType | None = Field(
        default=None,
        description="Checksum type used to verify the clone (default: MD5)",
    )


class CloneStatus(BaseModel):
    """Status dictionary returned by ``MediaStorage.get_clone_status``."""

    JobStatus: str | None = Field(
        default=None,
        description='Clone job status: "Complete", "Cloning", "InProgress", "Cancelled" '
        'or "Failed". "Complete" when no clone job has been started yet. Kept as a plain '
        "str because DaVinci Resolve reports statuses beyond the documented set",
    )
    CompletionPercentage: float | None = Field(
        default=None, description="Clone progress from 0.0 to 100.0"
    )
    Error: str | None = Field(
        default=None, description='Error message, set when JobStatus is "Failed"'
    )


###################################
# Normalize Audio Options (DR 21.1.0)


class NormalizeAudioSetLevelMode(Enum):
    """Set level modes accepted by ``NormalizeAudioOptions.setLevelMode``."""

    RELATIVE = _resolve.NORMALIZE_AUDIO_SET_LEVEL_RELATIVE
    INDEPENDENT = _resolve.NORMALIZE_AUDIO_SET_LEVEL_INDEPENDENT


class NormalizeAudioOptions(BaseModel):
    """Settings (``normalizeAudioOptions``) for ``Timeline.normalize_audio_level``.

    Note the lowercase/camelCase keys - these are the exact key names DaVinci Resolve
    expects. All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    normalizationMode: str | None = Field(
        default=None,
        description="One of the mode names returned by ``Timeline.get_normalize_audio_modes()`` "
        '(default: "Sample Peak Program")',
    )
    targetLevel: float | None = Field(
        default=None, description="Target level in dBFS, e.g. -9.0"
    )
    targetLoudness: float | None = Field(
        default=None, description="Target loudness in LKFS, e.g. -24.0"
    )
    setLevelMode: NormalizeAudioSetLevelMode | None = Field(
        default=None, description="Set level mode (default: RELATIVE)"
    )


###################################
# Auto Align Options (DR 21.1.0)


class AutoAlignSyncUsing(Enum):
    """Sync modes accepted by ``AutoAlignOptions.SyncUsing``."""

    WAVEFORM = _resolve.AUTO_ALIGN_CLIPS_USING_WAVEFORM
    TIMECODE = _resolve.AUTO_ALIGN_CLIPS_USING_TIMECODE


class AutoAlignWaveformTrack(Enum):
    """Special track values accepted by ``AutoAlignOptions.UseTrack``."""

    MIX = _resolve.AUTO_ALIGN_CLIPS_WAVEFORM_TRACK_MIX
    AUTOMATIC = _resolve.AUTO_ALIGN_CLIPS_WAVEFORM_TRACK_AUTOMATIC


class AutoAlignOptions(BaseModel):
    """Settings (``autoAlignOptions``) for ``Timeline.auto_align_clips``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    SyncUsing: AutoAlignSyncUsing | None = Field(
        default=None, description="What to sync on (default: TIMECODE)"
    )
    UseTrack: int | AutoAlignWaveformTrack | None = Field(
        default=None,
        description="Audio track index (1, 2, ...) used for waveform comparison, or an "
        "``AutoAlignWaveformTrack`` constant. Only used when SyncUsing is WAVEFORM (default: 1)",
    )


###################################
# Encrypt DCTL Options (DR 21.1.0)


class EncryptDCTLOptions(BaseModel):
    """Settings (``encryptDCTLOptions``) for ``Resolve.encrypt_dctl``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    Name: str | None = Field(
        default=None, description="Output filename. Defaults to the input filename"
    )
    Expiry: str | None = Field(
        default=None,
        description="Expiry date as a valid ISO 8601 string. No expiry when the value is empty",
    )
    OutputFolder: str | None = Field(
        default=None, description="Output folder. Defaults to the user's home folder"
    )


###################################
# Output Blanking (DR 21.1.0)


class OutputBlanking(BaseModel):
    """Blanking dictionary used by ``Timeline`` / ``TimelineItem`` output blanking.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    Top: int | None = Field(default=None, ge=0, description="Top blanking in pixels")
    Bottom: int | None = Field(
        default=None, ge=0, description="Bottom blanking in pixels"
    )
    Left: int | None = Field(default=None, ge=0, description="Left blanking in pixels")
    Right: int | None = Field(
        default=None, ge=0, description="Right blanking in pixels"
    )


###################################
# Fade Info (DR 21.1.0)


class FadeInfo(BaseModel):
    """Fades dictionary used by ``TimelineItem.get_fades`` / ``set_fades``.

    The durations apply to the item's video or audio fader, depending on the type of the
    timeline item. All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    FadeIn: int | None = Field(
        default=None, ge=0, description="Fade in duration in frames"
    )
    FadeOut: int | None = Field(
        default=None, ge=0, description="Fade out duration in frames"
    )


###################################
# Speed Options (DR 21.1.0)


class SpeedOptions(BaseModel):
    """Settings (``speedOptions``) for ``TimelineItem.set_speed``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    Percentage: float | None = Field(
        default=None,
        description="Clip speed in percent, e.g. 110.0. 0.0 freezes the frame",
    )
    PitchCorrection: bool | None = Field(
        default=None,
        description="Pitch correction of the linked audio. Defaults to the clip's existing state",
    )
    StretchKeyframesToFit: bool | None = Field(
        default=None,
        description="Stretch keyframes to fit the new duration (default: False)",
    )
    RippleTimeline: bool | None = Field(
        default=None,
        description="Ripple the timeline after the change (default: False)",
    )


###################################
# Transition Options (DR 21.1.0)


class TransitionOptions(BaseModel):
    """Settings (``transitionOptions``) for ``TimelineItem.add_transition``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    type: str | None = Field(
        default=None, description='Transition type name, e.g. "Cross Dissolve"'
    )
    category: Literal["simple", "fusion", "ofx", "audio"] | None = Field(
        default=None, description="Transition category"
    )
    position: Literal["start", "end"] | None = Field(
        default=None, description="Edge of the item to attach the transition to"
    )
    alignment: Literal["left", "center", "right"] | None = Field(
        default=None, description="Placement relative to the edge"
    )
    duration: int | None = Field(
        default=None,
        gt=0,
        description="Duration in frames. Automatically calculated when omitted",
    )


###################################
# Multicam Options (DR 21.1.0)


class MulticamAngleSyncMode(Enum):
    """Angle sync modes accepted by ``MulticamOptions.angleSyncMode``."""

    IN = _resolve.MULTICAM_ANGLE_SYNC_IN
    OUT = _resolve.MULTICAM_ANGLE_SYNC_OUT
    TIMECODE = _resolve.MULTICAM_ANGLE_SYNC_TIMECODE
    AUDIO = _resolve.MULTICAM_ANGLE_SYNC_AUDIO
    MARKER = _resolve.MULTICAM_ANGLE_SYNC_MARKER


class MulticamAudioMode(Enum):
    """Audio modes accepted by ``MulticamOptions.multicamAudioMode``."""

    ADAPTIVE = _resolve.MULTICAM_AUDIO_ADAPTIVE
    SOURCE = _resolve.MULTICAM_AUDIO_SOURCE
    REFERENCE = _resolve.MULTICAM_AUDIO_REFERENCE
    ALL = _resolve.MULTICAM_AUDIO_ALL


class MulticamAngleNameMode(Enum):
    """Angle name modes accepted by ``MulticamOptions.angleNameMode``."""

    SEQUENTIAL = _resolve.MULTICAM_ANGLE_NAME_SEQUENTIAL
    ANGLE = _resolve.MULTICAM_ANGLE_NAME_ANGLE
    CAMERA = _resolve.MULTICAM_ANGLE_NAME_CAMERA
    CLIP = _resolve.MULTICAM_ANGLE_NAME_CLIP
    FILE = _resolve.MULTICAM_ANGLE_NAME_FILE


class MulticamDetectSameCameraClipsMode(Enum):
    """Detection modes accepted by ``MulticamOptions.detectSameCameraClipsMode``."""

    BY_CAMERA_NUMBER = _resolve.MULTICAM_DETECT_BY_CAMERA_NUMBER
    BY_ANGLE = _resolve.MULTICAM_DETECT_BY_ANGLE
    BY_REEL_NUMBER = _resolve.MULTICAM_DETECT_BY_REEL_NUMBER
    BY_REEL_NAME = _resolve.MULTICAM_DETECT_BY_REEL_NAME
    BY_ROLL_CARD = _resolve.MULTICAM_DETECT_BY_ROLL_CARD
    NONE = _resolve.MULTICAM_DETECT_NONE


class FlattenMulticamGradeOption(Enum):
    """Grade options accepted by ``TimelineItem.flatten_multicam``."""

    COPY_GRADE = _resolve.FLATTEN_MULTICAM_COPY_GRADE
    RETAIN_GRADE_FROM_ANGLE = _resolve.FLATTEN_MULTICAM_RETAIN_GRADE_FROM_ANGLE


class MulticamOptions(BaseModel):
    """Settings (``multicamOptions``) for ``MediaPool.create_multicam_clip``.

    Note the lowercase/camelCase keys - these are the exact key names DaVinci Resolve
    expects. All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    name: str | None = Field(
        default=None,
        description="Clip name. Auto-generated from the first clip when omitted",
    )
    startTimecode: str | None = Field(
        default=None, description='Start timecode (default: "01:00:00:00")'
    )
    frameRate: float | None = Field(
        default=None,
        gt=0,
        description="Frame rate, e.g. 23.976. Defaults to the project timeline frame rate",
    )
    angleSyncMode: MulticamAngleSyncMode | None = Field(
        default=None, description="What to sync the angles on (default: TIMECODE)"
    )
    channelConfig: int | AudioSyncChannel | None = Field(
        default=None,
        description="Audio channel used for sync (1 - 8), or an ``AudioSyncChannel`` "
        "constant. Only used when angleSyncMode is AUDIO",
    )
    multicamAudioMode: MulticamAudioMode | None = Field(
        default=None, description="Multicam audio mode (default: SOURCE)"
    )
    angleNameMode: MulticamAngleNameMode | None = Field(
        default=None, description="How angles are named (default: SEQUENTIAL)"
    )
    splitAtGaps: bool | None = Field(
        default=None,
        description="Split angles at gaps (default: False). Only used when angleSyncMode is AUDIO",
    )
    useFullClipExtents: bool | None = Field(
        default=None, description="Use the full extents of each clip (default: False)"
    )
    createBinForSourceClips: bool | None = Field(
        default=None, description="Create a bin for the source clips (default: True)"
    )
    detectSameCameraClipsMode: MulticamDetectSameCameraClipsMode | None = Field(
        default=None,
        description="How to detect clips from the same camera (default: NONE)",
    )


###################################
# Multicam Smart Switch Settings (DR 21.1.0)


class SmartSwitchAnalysisMode(Enum):
    """Analysis modes accepted by ``SmartSwitchSettings.analysisMode``."""

    NONE = _resolve.SMART_SWITCH_ANALYSIS_MODE_NONE
    DETECT_WIDE_ANGLE = _resolve.SMART_SWITCH_ANALYSIS_MODE_DETECT_WIDE_ANGLE
    AUDIO_ONLY = _resolve.SMART_SWITCH_ANALYSIS_MODE_AUDIO_ONLY


class SmartSwitchWideAngleFrequency(Enum):
    """Wide angle frequencies accepted by ``SmartSwitchSettings.wideAngleFrequency``."""

    LOW = _resolve.SMART_SWITCH_WIDE_ANGLE_FREQ_LOW
    MEDIUM = _resolve.SMART_SWITCH_WIDE_ANGLE_FREQ_MEDIUM
    HIGH = _resolve.SMART_SWITCH_WIDE_ANGLE_FREQ_HIGH


class SmartSwitchQuality(Enum):
    """Quality settings accepted by ``SmartSwitchSettings.quality``."""

    FASTER = _resolve.SMART_SWITCH_QUALITY_FASTER
    BETTER = _resolve.SMART_SWITCH_QUALITY_BETTER


class SmartSwitchSettings(BaseModel):
    """Settings (``smartSwitchSettings``) for ``TimelineItem.perform_multicam_smart_switch``.

    Note the camelCase keys - these are the exact key names DaVinci Resolve expects.
    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    minEditDuration: float | None = Field(
        default=None,
        ge=0.5,
        le=10.0,
        description="Minimum edit duration in seconds, 0.5 to 10.0 (default: 1.0)",
    )
    editChangeDelay: float | None = Field(
        default=None,
        ge=0.0,
        le=2.0,
        description="Edit change delay in seconds, 0.0 to 2.0 (default: 0.3)",
    )
    isAutoDetectWideAngle: bool | None = Field(
        default=None,
        description="Auto-detect the wide angle from analysis (default: True)",
    )
    analysisMode: SmartSwitchAnalysisMode | None = Field(
        default=None, description="Analysis mode. Overrides isAutoDetectWideAngle"
    )
    wideAngleID: str | None = Field(
        default=None,
        description='Wide angle name, or "None" to disable. Used when isAutoDetectWideAngle is False',
    )
    wideAngleFrequency: SmartSwitchWideAngleFrequency | None = Field(
        default=None, description="Wide angle frequency (default: MEDIUM)"
    )
    isUseWideAngleForIntroOutro: bool | None = Field(
        default=None,
        description="Use the wide angle for intro and outro (default: True)",
    )
    isUseWideAngleForSilence: bool | None = Field(
        default=None, description="Use the wide angle for silence (default: True)"
    )
    switchOnVideoOnly: bool | None = Field(
        default=None,
        description="Switch on video only (default: False). Not supported in adaptive or "
        "source audio mode",
    )
    quality: SmartSwitchQuality | None = Field(
        default=None, description="Analysis quality (default: BETTER)"
    )


###################################
# Project Settings Preset Info (DR 21.1.0)


class ProjectSettingsPresetInfo(BaseModel):
    """One entry of the list returned by ``Project.get_project_settings_preset_list``."""

    Name: str | None = Field(default=None, description="Preset name")
    Width: int | None = Field(default=None, description="Resolution width, e.g. 1920")
    Height: int | None = Field(default=None, description="Resolution height, e.g. 1080")


###################################
# Project Attributes (DR 21.0.3)


class ProjectAttributes(BaseModel):
    """One value of the dict returned by
    ``ProjectManager.get_project_attributes_in_current_folder``."""

    lastModifiedDate: str | None = Field(
        default=None,
        description='Last modified date in ISO 8601 format, e.g. "2024-06-15T09:30:00+05:30"',
    )
    creationDate: str | None = Field(
        default=None,
        description='Creation date in ISO 8601 format, e.g. "2024-06-15T09:30:00+05:30"',
    )
    notes: str | None = Field(default=None, description="Project notes")
    liveCollaborationMode: str | None = Field(
        default=None, description='"multi_user" or "single_user"'
    )


###################################
# Transcription (DR 21.1.0)


class TranscriptionWord(BaseModel):
    """A single word of a ``TranscriptionSegment``."""

    start: str | None = Field(default=None, description="Start timecode")
    end: str | None = Field(default=None, description="End timecode")
    text: str | None = Field(
        default=None, description='Word text. "(...)" denotes silence'
    )


class TranscriptionSegment(BaseModel):
    """A single segment of a ``Transcription``."""

    start: str | None = Field(
        default=None, description='Start timecode, e.g. "01:00:02:05"'
    )
    end: str | None = Field(
        default=None, description='End timecode, e.g. "01:00:04:10"'
    )
    text: str | None = Field(
        default=None,
        description='Concatenated text of all words in the segment. "(...)" denotes silence',
    )
    speaker: str | None = Field(
        default=None,
        description="Speaker name if speaker detection was used, None otherwise",
    )
    words: list[TranscriptionWord] = Field(
        default_factory=list, description="Words of this segment"
    )


class Transcription(BaseModel):
    """Transcription data returned by ``MediaPoolItem.get_transcription``."""

    language: str | None = Field(
        default=None, description="Transcription language code"
    )
    segments: list[TranscriptionSegment] = Field(
        default_factory=list, description="Transcription segments"
    )


###################################
# Timeline Item Properties (DR 21.1.0)


class DynamicZoomEase(Enum):
    """Ease modes accepted by ``TimelineItemProperties.DynamicZoomEase``."""

    LINEAR = _resolve.DYNAMIC_ZOOM_EASE_LINEAR
    IN = _resolve.DYNAMIC_ZOOM_EASE_IN
    OUT = _resolve.DYNAMIC_ZOOM_EASE_OUT
    IN_AND_OUT = _resolve.DYNAMIC_ZOOM_EASE_IN_AND_OUT


class CompositeMode(Enum):
    """Composite modes accepted by ``TimelineItemProperties.CompositeMode``."""

    NORMAL = _resolve.COMPOSITE_NORMAL
    ADD = _resolve.COMPOSITE_ADD
    SUBTRACT = _resolve.COMPOSITE_SUBTRACT
    DIFF = _resolve.COMPOSITE_DIFF
    MULTIPLY = _resolve.COMPOSITE_MULTIPLY
    SCREEN = _resolve.COMPOSITE_SCREEN
    OVERLAY = _resolve.COMPOSITE_OVERLAY
    HARDLIGHT = _resolve.COMPOSITE_HARDLIGHT
    SOFTLIGHT = _resolve.COMPOSITE_SOFTLIGHT
    DARKEN = _resolve.COMPOSITE_DARKEN
    LIGHTEN = _resolve.COMPOSITE_LIGHTEN
    COLOR_DODGE = _resolve.COMPOSITE_COLOR_DODGE
    COLOR_BURN = _resolve.COMPOSITE_COLOR_BURN
    EXCLUSION = _resolve.COMPOSITE_EXCLUSION
    HUE = _resolve.COMPOSITE_HUE
    SATURATE = _resolve.COMPOSITE_SATURATE
    COLORIZE = _resolve.COMPOSITE_COLORIZE
    LUMA_MASK = _resolve.COMPOSITE_LUMA_MASK
    DIVIDE = _resolve.COMPOSITE_DIVIDE
    LINEAR_DODGE = _resolve.COMPOSITE_LINEAR_DODGE
    LINEAR_BURN = _resolve.COMPOSITE_LINEAR_BURN
    LINEAR_LIGHT = _resolve.COMPOSITE_LINEAR_LIGHT
    VIVID_LIGHT = _resolve.COMPOSITE_VIVID_LIGHT
    PIN_LIGHT = _resolve.COMPOSITE_PIN_LIGHT
    HARD_MIX = _resolve.COMPOSITE_HARD_MIX
    LIGHTER_COLOR = _resolve.COMPOSITE_LIGHTER_COLOR
    DARKER_COLOR = _resolve.COMPOSITE_DARKER_COLOR
    FOREGROUND = _resolve.COMPOSITE_FOREGROUND
    ALPHA = _resolve.COMPOSITE_ALPHA
    INVERTED_ALPHA = _resolve.COMPOSITE_INVERTED_ALPHA
    LUM = _resolve.COMPOSITE_LUM
    INVERTED_LUM = _resolve.COMPOSITE_INVERTED_LUM


class RetimeProcess(Enum):
    """Retime processes accepted by ``TimelineItemProperties.RetimeProcess``."""

    USE_PROJECT = _resolve.RETIME_USE_PROJECT
    NEAREST = _resolve.RETIME_NEAREST
    FRAME_BLEND = _resolve.RETIME_FRAME_BLEND
    OPTICAL_FLOW = _resolve.RETIME_OPTICAL_FLOW


class MotionEstimation(Enum):
    """Motion estimation modes accepted by ``TimelineItemProperties.MotionEstimation``."""

    USE_PROJECT = _resolve.MOTION_EST_USE_PROJECT
    STANDARD_FASTER = _resolve.MOTION_EST_STANDARD_FASTER
    STANDARD_BETTER = _resolve.MOTION_EST_STANDARD_BETTER
    ENHANCED_FASTER = _resolve.MOTION_EST_ENHANCED_FASTER
    ENHANCED_BETTER = _resolve.MOTION_EST_ENHANCED_BETTER
    SPEED_WARP_FASTER = _resolve.MOTION_EST_SPEED_WARP_FASTER
    SPEED_WARP_BETTER = _resolve.MOTION_EST_SPEED_WARP_BETTER

    ## Add at DR 21.1.0
    METAL = _resolve.MOTION_EST_METAL


class Scaling(Enum):
    """Scaling modes accepted by ``TimelineItemProperties.Scaling``."""

    USE_PROJECT = _resolve.SCALE_USE_PROJECT
    CROP = _resolve.SCALE_CROP
    FIT = _resolve.SCALE_FIT
    FILL = _resolve.SCALE_FILL
    STRETCH = _resolve.SCALE_STRETCH


class ResizeFilter(Enum):
    """Resize filters accepted by ``TimelineItemProperties.ResizeFilter``."""

    USE_PROJECT = _resolve.RESIZE_FILTER_USE_PROJECT
    SHARPER = _resolve.RESIZE_FILTER_SHARPER
    SMOOTHER = _resolve.RESIZE_FILTER_SMOOTHER
    BICUBIC = _resolve.RESIZE_FILTER_BICUBIC
    BILINEAR = _resolve.RESIZE_FILTER_BILINEAR
    BESSEL = _resolve.RESIZE_FILTER_BESSEL
    BOX = _resolve.RESIZE_FILTER_BOX
    CATMULL_ROM = _resolve.RESIZE_FILTER_CATMULL_ROM
    CUBIC = _resolve.RESIZE_FILTER_CUBIC
    GAUSSIAN = _resolve.RESIZE_FILTER_GAUSSIAN
    LANCZOS = _resolve.RESIZE_FILTER_LANCZOS
    MITCHELL = _resolve.RESIZE_FILTER_MITCHELL
    NEAREST_NEIGHBOR = _resolve.RESIZE_FILTER_NEAREST_NEIGHBOR
    QUADRATIC = _resolve.RESIZE_FILTER_QUADRATIC
    SINC = _resolve.RESIZE_FILTER_SINC
    LINEAR = _resolve.RESIZE_FILTER_LINEAR


class DialogueLevelerMode(Enum):
    """Modes accepted by ``TimelineItemProperties.AudioDialogueLevelerMode``."""

    ALLOW_WIDER_DYNAMICS = _resolve.DIALOGUE_LEVELER_MODE_ALLOW_WIDER_DYNAMICS
    OPTIMIZE_MODERATE_LEVELS = _resolve.DIALOGUE_LEVELER_MODE_OPTIMIZE_MODERATE_LEVELS
    MORE_LIFT_FOR_LOW_LEVELS = _resolve.DIALOGUE_LEVELER_MODE_MORE_LIFT_FOR_LOW_LEVELS
    LIFT_SOFT_WHISPERY_SOURCES = (
        _resolve.DIALOGUE_LEVELER_MODE_LIFT_SOFT_WHISPERY_SOURCES
    )


# ``TimelineItemProperties`` has fields whose names are identical to the enums that type
# them (``CompositeMode``, ``Scaling``, ...). Inside a class body the field assignment
# happens before its annotation is evaluated, and pydantic also resolves annotations
# against the class namespace, so the bare enum name would resolve to the field itself.
# These private aliases give the annotations an unshadowed name to bind to.
_DynamicZoomEase = DynamicZoomEase
_CompositeMode = CompositeMode
_RetimeProcess = RetimeProcess
_MotionEstimation = MotionEstimation
_Scaling = Scaling
_ResizeFilter = ResizeFilter


class TimelineItemProperties(BaseModel):
    """Inspector properties used by ``TimelineItem.get_properties`` / ``set_properties``.

    Field names are the exact property keys DaVinci Resolve expects. All fields are
    optional; only fields explicitly set are sent (use ``model_dump(exclude_none=True)``).
    Values beyond the accepted range are clipped by DaVinci Resolve.

    ``Pan``, ``Tilt``, ``AnchorPointX``, ``AnchorPointY``, ``CropLeft``, ``CropRight``,
    ``CropTop`` and ``CropBottom`` are bounded by the clip's width/height, so they carry
    no static range constraint.
    """

    model_config = ConfigDict(use_enum_values=True)

    # --- Transform ---
    TransformEnabled: bool | None = Field(
        default=None,
        description="Enable/disable the Transform filter section (DR 21.1.0+)",
    )
    Pan: float | None = Field(default=None, description="-4.0*width to 4.0*width")
    Tilt: float | None = Field(default=None, description="-4.0*height to 4.0*height")
    ZoomX: float | None = Field(
        default=None, ge=0.0, le=100.0, description="0.0 to 100.0"
    )
    ZoomY: float | None = Field(
        default=None, ge=0.0, le=100.0, description="0.0 to 100.0"
    )
    ZoomGang: bool | None = Field(default=None, description="Gang ZoomX and ZoomY")
    RotationAngle: float | None = Field(
        default=None, ge=-360.0, le=360.0, description="-360.0 to 360.0"
    )
    AnchorPointX: float | None = Field(
        default=None, description="-4.0*width to 4.0*width"
    )
    AnchorPointY: float | None = Field(
        default=None, description="-4.0*height to 4.0*height"
    )
    Pitch: float | None = Field(
        default=None, ge=-1.5, le=1.5, description="-1.5 to 1.5"
    )
    Yaw: float | None = Field(default=None, ge=-1.5, le=1.5, description="-1.5 to 1.5")
    FlipX: bool | None = Field(default=None, description="Flip horizontally")
    FlipY: bool | None = Field(default=None, description="Flip vertically")

    # --- Cropping ---
    CroppingEnabled: bool | None = Field(
        default=None,
        description="Enable/disable the Cropping filter section (DR 21.1.0+)",
    )
    CropLeft: float | None = Field(default=None, ge=0.0, description="0.0 to width")
    CropRight: float | None = Field(default=None, ge=0.0, description="0.0 to width")
    CropTop: float | None = Field(default=None, ge=0.0, description="0.0 to height")
    CropBottom: float | None = Field(default=None, ge=0.0, description="0.0 to height")
    CropSoftness: float | None = Field(
        default=None, ge=-100.0, le=100.0, description="-100.0 to 100.0"
    )
    CropRetain: bool | None = Field(
        default=None, description='The "Retain Image Position" checkbox'
    )

    # --- Dynamic Zoom ---
    DynamicZoomEnabled: bool | None = Field(
        default=None,
        description="Enable/disable the Dynamic Zoom filter section (DR 21.1.0+)",
    )
    DynamicZoomEase: _DynamicZoomEase | None = Field(
        default=None, description="Dynamic zoom ease mode"
    )

    # --- Composite ---
    CompositeEnabled: bool | None = Field(
        default=None,
        description="Enable/disable the Composite filter section (DR 21.1.0+)",
    )
    CompositeMode: _CompositeMode | None = Field(
        default=None, description="Composite mode"
    )
    Opacity: float | None = Field(
        default=None, ge=0.0, le=100.0, description="0.0 to 100.0"
    )

    # --- Lens Correction ---
    LensCorrectionEnabled: bool | None = Field(
        default=None,
        description="Enable/disable the Lens Correction filter section (DR 21.1.0+)",
    )
    Distortion: float | None = Field(
        default=None, ge=-1.0, le=1.0, description="-1.0 to 1.0"
    )

    # --- Retime and Scaling ---
    RetimeAndScalingEnabled: bool | None = Field(
        default=None,
        description="Enable/disable the Retime and Scaling filter section (DR 21.1.0+)",
    )
    RetimeProcess: _RetimeProcess | None = Field(
        default=None, description="Retime process"
    )
    MotionEstimation: _MotionEstimation | None = Field(
        default=None, description="Motion estimation mode"
    )
    Scaling: _Scaling | None = Field(default=None, description="Scaling mode")
    ResizeFilter: _ResizeFilter | None = Field(
        default=None, description="Resize filter"
    )

    # --- Audio (DR 21.1.0+) ---
    AudioVolumeEnabled: bool | None = Field(
        default=None, description="Enable/disable the audio volume filter"
    )
    AudioVolume: float | None = Field(
        default=None, ge=-100.0, le=30.0, description="-100.0 to 30.0 dB"
    )
    AudioPanEnabled: bool | None = Field(
        default=None, description="Enable/disable the audio pan filter"
    )
    AudioPan: float | None = Field(
        default=None, ge=-100.0, le=100.0, description="-100.0 to 100.0"
    )
    AudioPitchEnabled: bool | None = Field(
        default=None, description="Enable/disable the audio pitch filter"
    )
    AudioPitchSemiTones: float | None = Field(
        default=None, ge=-24.0, le=24.0, description="-24.0 to 24.0"
    )
    AudioPitchCents: float | None = Field(
        default=None, ge=-100.0, le=100.0, description="-100.0 to 100.0"
    )

    # --- Voice Isolation (DR 21.1.0+, active timeline only) ---
    AudioVoiceIsolationEnabled: bool | None = Field(
        default=None, description="Enable/disable Voice Isolation"
    )
    AudioVoiceIsolationAmount: int | None = Field(
        default=None, ge=0, le=100, description="Isolation strength, 0 to 100"
    )

    # --- Dialogue Leveler (DR 21.1.0+, active timeline only) ---
    AudioDialogueLevelerEnabled: bool | None = Field(
        default=None, description="Enable/disable the Dialogue Leveler"
    )
    AudioDialogueLevelerMode: DialogueLevelerMode | None = Field(
        default=None, description="Dialogue Leveler mode"
    )
    AudioDialogueLevelerReduceLoudDialogue: bool | None = Field(
        default=None, description="Reduce loud dialogue"
    )
    AudioDialogueLevelerLiftSoftDialogue: bool | None = Field(
        default=None, description="Lift soft dialogue"
    )
    AudioDialogueLevelerBackgroundReduction: bool | None = Field(
        default=None, description="Enable background reduction"
    )
    AudioDialogueLevelerOutputGain: float | None = Field(
        default=None, ge=0.0, le=6.0, description="0.0 to 6.0 dB"
    )

    # --- Transition (DR 21.1.2+, transition items only) ---
    # TransitionType and TransitionCategory are read only. They are excluded from
    # model_dump() so a model filled from get_properties() can be passed back to
    # set_properties(), which rejects the whole call when it sees a read-only key.
    TransitionType: str | None = Field(
        default=None,
        exclude=True,
        description='Transition type name, e.g. "Cross Dissolve" (read only)',
    )
    TransitionCategory: Literal["simple", "fusion", "ofx", "audio"] | None = Field(
        default=None, exclude=True, description="Transition category (read only)"
    )
    TransitionDuration: int | None = Field(
        default=None, gt=0, description="Transition duration in frames"
    )
    TransitionAlignment: Literal["left", "center", "right"] | None = Field(
        default=None,
        description="Placement of the transition relative to the edit point",
    )


###################################
# Analysis and render job status (DR 21.1.1)
#
# DR 21.1.1 made TranscribeAudio, AnalyzeForSlate, CreateSubtitlesFromAudio,
# DetectSceneCuts, SmartReframe and RenderWithQuickExport non-blocking. These models
# are returned by the matching ``Project.get_*_status`` methods. ``JobStatus`` is a plain
# str, as DaVinci Resolve may report values beyond the documented set.


class QuickExportRenderStatus(BaseModel):
    """Status returned by ``Project.get_render_with_quick_export_status`` and
    ``Project.render_photos_with_quick_export``."""

    JobStatus: str | None = Field(
        default=None,
        description='"Rendering", "Render Complete", "Render Failed", "Render Cancelled", '
        '"Upload Pending", "Uploading", "Upload Completed", "Upload Failed", '
        '"Upload Cancelled", "Inactive" or "Unexpected"',
    )
    CompletionPercentage: int | None = Field(
        default=None, description="Completion percentage (set for rendering jobs)"
    )
    TimeTakenToRenderInMs: int | None = Field(
        default=None, description="Time taken to render (set on completion)"
    )
    EstimatedTimeRemainingInMs: int | None = Field(
        default=None, description="Time remaining to render (set for rendering jobs)"
    )
    Error: str | None = Field(
        default=None, description="Error details (set on failure)"
    )


class TranscribeAudioStatus(BaseModel):
    """Status returned by ``Project.get_transcribe_audio_status``."""

    JobStatus: str | None = Field(
        default=None,
        description='"Inactive", "Initializing", "Analyzing", "Cancelling", "Cancelled" '
        'or "Complete"',
    )
    CompletionPercentage: int | None = Field(
        default=None, description="Completion percentage (set while in progress)"
    )
    CurrentClipIndex: int | None = Field(
        default=None,
        description="Index of the clip being analyzed (set while in progress)",
    )
    TotalClips: int | None = Field(
        default=None, description="Total clips to analyze (set while in progress)"
    )
    EstimatedTimeRemaining: int | None = Field(
        default=None, description="Time remaining in seconds (set while in progress)"
    )
    Error: str | None = Field(
        default=None, description="Error details (set on failure)"
    )


class SlateAnalysisStatus(BaseModel):
    """Status returned by ``Project.get_analyze_for_slate_status``."""

    JobStatus: str | None = Field(
        default=None,
        description='"Inactive", "Initializing", "Analyzing", "Cancelling", "Cancelled", '
        '"Complete" or "Failed"',
    )
    CompletionPercentage: int | None = Field(
        default=None, description="Completion percentage (set during analysis)"
    )
    CurrentClipIndex: int | None = Field(
        default=None,
        description="Index of the clip being analyzed (set during analysis)",
    )
    TotalClips: int | None = Field(
        default=None, description="Total clips to analyze (set during analysis)"
    )
    EstimatedTimeRemaining: int | None = Field(
        default=None, description="Time remaining in seconds (set during analysis)"
    )
    Error: str | None = Field(
        default=None, description="Error details (set on failure)"
    )


class SmartReframeStatus(BaseModel):
    """Status returned by ``Project.get_smart_reframe_status``."""

    JobStatus: str | None = Field(
        default=None,
        description='"Inactive", "Initializing", "Analyzing", "Cancelled", "Complete" '
        'or "Failed"',
    )
    CompletionPercentage: int | None = Field(
        default=None, description="Completion percentage (set during analysis)"
    )
    AnalysisSpeed: float | None = Field(
        default=None, description="Analysis speed in fps (set during analysis)"
    )
    EstimatedTimeRemaining: int | None = Field(
        default=None, description="Time remaining in seconds (set during analysis)"
    )
    Error: str | None = Field(
        default=None, description="Error details (set on failure)"
    )


class DetectSceneCutsStatus(BaseModel):
    """Status returned by ``Project.get_detect_scene_cuts_status``."""

    JobStatus: str | None = Field(
        default=None, description='"Inactive", "Analyzing", "Complete" or "Cancelled"'
    )
    CompletionPercentage: int | None = Field(
        default=None, description="Completion percentage (set during analysis)"
    )
    AnalysisSpeed: float | None = Field(
        default=None, description="Analysis speed in fps (set during analysis)"
    )
    EstimatedTimeRemaining: int | None = Field(
        default=None, description="Time remaining in seconds (set during analysis)"
    )


class CreateSubtitlesFromAudioStatus(BaseModel):
    """Status returned by ``Project.get_create_subtitles_from_audio_status``."""

    JobStatus: str | None = Field(
        default=None,
        description='"Inactive", "Initializing", "Analyzing", "Cancelling", "Cancelled", '
        '"Complete" or "Failed"',
    )
    CompletionPercentage: int | None = Field(
        default=None, description="Completion percentage (set during analysis)"
    )
    AnalysisSpeed: float | None = Field(
        default=None, description="Analysis speed (set during analysis)"
    )
    EstimatedTimeRemaining: int | None = Field(
        default=None, description="Time remaining in seconds (set during analysis)"
    )
    Error: str | None = Field(
        default=None, description="Error details (set on failure)"
    )


###################################
# Effects (DR 21.1.2)


class EffectInfo(BaseModel):
    """Effect description returned by ``Resolve.get_effects_list`` and
    ``Effect.get_info``. Pass ``category`` and ``id`` to ``add_effect``."""

    category: str | None = Field(default=None, description='"fusion", "ofx" or "audio"')
    id: str | None = Field(default=None, description="Unique identifier of the effect")
    name: str | None = Field(default=None, description="Display name of the effect")


###################################
# Export Frame (DR 21.1.2)


class ExportFrameOptions(BaseModel):
    """Settings (``exportFrameOptions``) for ``Timeline`` / ``TimelineItem`` /
    ``MediaPoolItem`` / ``PhotoAlbumItem`` ``export_frame``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    outputType: Literal["file", "encodedString"] | None = Field(
        default=None,
        description='"file" writes filePath, "encodedString" returns base64 data '
        '(default: "encodedString")',
    )
    encodedImageFormat: Literal["jpg", "png"] | None = Field(
        default=None,
        description='Image format when outputType is "encodedString" (default: "jpg")',
    )
    filePath: str | None = Field(
        default=None,
        description="Output file path, format inferred from the extension. Required when "
        'outputType is "file"',
    )
    maxDimension: int | None = Field(
        default=None,
        ge=0,
        description="Caps the longer edge in pixels, scaling the other edge "
        "proportionally (default: 0, no scaling)",
    )
    quality: int | None = Field(
        default=None,
        ge=1,
        le=100,
        description="Image quality, 1 to 100 (JPEG only, default: 100) (DR 21.2+)",
    )
    roiX: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Left edge of the region of interest as a fraction of frame width, "
        "0.0 to 1.0 (default: 0.0) (DR 21.2+)",
    )
    roiY: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Top edge of the region of interest as a fraction of frame height, "
        "0.0 to 1.0 (default: 0.0) (DR 21.2+)",
    )
    roiWidth: float | None = Field(
        default=None,
        gt=0.0,
        le=1.0,
        description="Width of the region of interest as a fraction of frame width, "
        "0.0 to 1.0 (default: 1.0; jpg and png output only) (DR 21.2+)",
    )
    roiHeight: float | None = Field(
        default=None,
        gt=0.0,
        le=1.0,
        description="Height of the region of interest as a fraction of frame height, "
        "0.0 to 1.0 (default: 1.0) (DR 21.2+)",
    )

    @model_validator(mode="after")
    def _file_output_needs_path(self) -> "ExportFrameOptions":
        if self.outputType == "file" and not self.filePath:
            raise ValueError('filePath is required when outputType is "file"')
        return self


class ExportFrameResult(BaseModel):
    """Result returned by the ``export_frame`` methods."""

    success: bool | None = Field(
        default=None, description="True if the frame was exported successfully"
    )
    error: str | None = Field(
        default=None, description="Error message (set on failure)"
    )
    data: str | None = Field(
        default=None,
        description='Base64-encoded image bytes (set when outputType is "encodedString" '
        "and success is True)",
    )
    width: int | None = Field(
        default=None,
        description="Width in pixels of the exported frame, after maxDimension was "
        "applied (set when success is True) (DR 21.2+)",
    )
    height: int | None = Field(
        default=None,
        description="Height in pixels of the exported frame, after maxDimension was "
        "applied (set when success is True) (DR 21.2+)",
    )

    def decode_data(self) -> bytes | None:
        """Returns the image bytes decoded from ``data``, or None when there is no data."""
        if not self.data:
            return None
        return base64.b64decode(self.data)


###################################
# Export Thumbnails (DR 21.2)


class ThumbnailFrame(BaseModel):
    """One frame entry for ``export_thumbnails``.

    A plain ``int`` (bare frame offset) is also accepted wherever this type is used.
    Use this class only when you want to set a custom cell label.
    """

    frameOffset: int = Field(description="0-based frame offset into the source")
    label: str | None = Field(
        default=None,
        description="Label drawn over the cell (default: the frame offset as a string)",
    )


class ExportThumbnailsOptions(BaseModel):
    """Settings (``export_thumbnails_options``) for ``Timeline`` / ``TimelineItem`` /
    ``MediaPoolItem`` / ``PhotoAlbum`` ``export_thumbnails``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    outputType: Literal["file", "encodedString"] | None = Field(
        default=None,
        description='"file" writes filePath, "encodedString" returns base64 data '
        '(default: "encodedString")',
    )
    encodedImageFormat: Literal["jpg", "png"] | None = Field(
        default=None,
        description='Image format when outputType is "encodedString" (default: "jpg")',
    )
    filePath: str | None = Field(
        default=None,
        description="Output file path, format inferred from the extension. Required when "
        'outputType is "file"',
    )
    maxDimension: int | None = Field(
        default=None,
        ge=0,
        description="Caps the longer edge of the composited sheet in pixels (default: 0, "
        "no scaling). Budget is split across cells, so more frames means smaller cells",
    )
    quality: int | None = Field(
        default=None,
        ge=1,
        le=100,
        description="JPEG quality in percent, 1 to 100 (JPEG only, default: 100)",
    )

    @model_validator(mode="after")
    def _file_output_needs_path(self) -> "ExportThumbnailsOptions":
        if self.outputType == "file" and not self.filePath:
            raise ValueError('filePath is required when outputType is "file"')
        return self


class ExportThumbnailsResult(BaseModel):
    """Result returned by the ``export_thumbnails`` methods."""

    success: bool | None = Field(
        default=None, description="True if the thumbnails were composited successfully"
    )
    error: str | None = Field(
        default=None, description="Error message (set on failure)"
    )
    data: str | None = Field(
        default=None,
        description='Base64-encoded sheet bytes (set when outputType is "encodedString" '
        "and success is True)",
    )
    width: int | None = Field(
        default=None,
        description="Width of the composited sheet in pixels (set when success is True)",
    )
    height: int | None = Field(
        default=None,
        description="Height of the composited sheet in pixels (set when success is True)",
    )
    columns: int | None = Field(
        default=None,
        description="Cells per row, chosen to keep the sheet near square (set when "
        "success is True)",
    )
    rows: int | None = Field(
        default=None,
        description="Rows of the grid; cells fill left-to-right, top-to-bottom in the "
        "order frames were given (set when success is True)",
    )
    cellWidth: int | None = Field(
        default=None,
        description="Width of one cell in pixels (set when success is True)",
    )
    cellHeight: int | None = Field(
        default=None,
        description="Height of one cell in pixels (set when success is True)",
    )

    def decode_data(self) -> bytes | None:
        """Returns the composited sheet decoded from ``data``, or None when there is no data."""
        if not self.data:
            return None
        return base64.b64decode(self.data)


###################################
# Extras Download Manager (DR 21.2)


class ExtrasPackageInfo(BaseModel):
    """An Extras Download Manager package returned by ``Resolve.get_extras_packages``.

    Pass ``name`` to ``Resolve.install_extras_package`` or
    ``Resolve.uninstall_extras_package`` to manage the package.
    """

    name: str | None = Field(
        default=None,
        description="Display name and install identifier, e.g. 'AI Slate ID'",
    )
    description: str | None = Field(
        default=None, description="Localized description of the package"
    )
    status: Literal["installed", "downloading", "installing", "notInstalled"] | None = (
        Field(default=None, description="Current package state")
    )
    progress: float | None = Field(
        default=None,
        description="How far the current phase has got, 0.0 to 1.0",
    )
    downloadSize: int | None = Field(default=None, description="Download size in bytes")
    installedSize: int | None = Field(
        default=None, description="Size on disk once installed, in bytes"
    )


###################################
# Timeline Item editing (DR 21.1.2)


class TimelineItemPosition(BaseModel):
    """Position used by ``TimelineItem.get_position`` / ``set_position`` and
    ``Timeline.move_items``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    trackType: Literal["video", "audio", "subtitle"] | None = Field(
        default=None,
        description="Track type. Returned by get_position, ignored by set_position and "
        "move_items",
    )
    trackIndex: int | None = Field(
        default=None,
        ge=1,
        description="1-based track index. Omit to keep the current track",
    )
    startFrame: float | None = Field(
        default=None, description="Start frame. Omit to keep the current frame"
    )


class KeyframeTiming(Enum):
    """Keyframe timing modes accepted by ``CopyAttributesOptions.keyframeTiming``."""

    MAINTAIN = _resolve.KEYFRAME_TIMING_MAINTAIN
    STRETCH_TO_FIT = _resolve.KEYFRAME_TIMING_STRETCH_TO_FIT


class CopyAttributesOptions(BaseModel):
    """Settings (``copyAttributesOptions``) for ``TimelineItem.copy_attributes``.

    Mirrors the Edit page's "Paste Attributes" dialog. The ``all*`` flags select a
    whole group. All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    keyframeTiming: KeyframeTiming | None = Field(
        default=None, description="Default: KeyframeTiming.MAINTAIN"
    )

    # --- Clip attributes ---
    allClipAttributes: bool | None = Field(
        default=None, description="Copy all clip attributes (clipColor, flags, markers)"
    )
    clipColor: bool | None = Field(default=None, description="Copy clip color")
    flags: bool | None = Field(default=None, description="Copy flags")
    markers: bool | None = Field(default=None, description="Copy markers")

    # --- Video attributes ---
    allVideoAttributes: bool | None = Field(
        default=None, description="Copy all video attributes"
    )
    compositionMode: bool | None = Field(
        default=None, description="Copy composition mode"
    )
    opacity: bool | None = Field(default=None, description="Copy opacity")
    position: bool | None = Field(default=None, description="Copy position")
    rotationAngle: bool | None = Field(default=None, description="Copy rotation angle")
    anchorPoint: bool | None = Field(default=None, description="Copy anchor point")
    pitch: bool | None = Field(default=None, description="Copy pitch")
    yaw: bool | None = Field(default=None, description="Copy yaw")
    allZoomAttributes: bool | None = Field(
        default=None, description="Copy all zoom attributes (scaleX, scaleY)"
    )
    scaleX: bool | None = Field(default=None, description="Copy scale X")
    scaleY: bool | None = Field(default=None, description="Copy scale Y")
    allCropAttributes: bool | None = Field(
        default=None, description="Copy all crop attributes"
    )
    cropLeft: bool | None = Field(default=None, description="Copy left crop")
    cropRight: bool | None = Field(default=None, description="Copy right crop")
    cropTop: bool | None = Field(default=None, description="Copy top crop")
    cropBottom: bool | None = Field(default=None, description="Copy bottom crop")
    cropSoftness: bool | None = Field(default=None, description="Copy crop softness")
    retainImagePosition: bool | None = Field(
        default=None, description="Retain image position when copying crop"
    )
    allFlipAttributes: bool | None = Field(
        default=None, description="Copy all flip attributes (flipV, flipH)"
    )
    flipV: bool | None = Field(default=None, description="Copy vertical flip")
    flipH: bool | None = Field(default=None, description="Copy horizontal flip")
    retimeProcess: bool | None = Field(default=None, description="Copy retime process")
    motionEstimation: bool | None = Field(
        default=None, description="Copy motion estimation"
    )
    videoPlugins: bool | None = Field(
        default=None, description="Copy video plugins/filters"
    )
    colorCorrection: bool | None = Field(
        default=None, description="Copy color correction/grade"
    )
    fusionEffects: bool | None = Field(default=None, description="Copy Fusion effects")

    # --- Audio attributes ---
    allAudioAttributes: bool | None = Field(
        default=None,
        description="Copy all audio attributes (audioVolume, audioPlugins, audioEqualizer)",
    )
    audioVolume: bool | None = Field(default=None, description="Copy audio volume")
    audioPlugins: bool | None = Field(
        default=None, description="Copy audio plugins/filters"
    )
    audioEqualizer: bool | None = Field(
        default=None, description="Copy audio equalizer"
    )

    # --- Retime ---
    retimeEffect: bool | None = Field(
        default=None, description="Copy retime/speed timemap"
    )
    rippleSequence: bool | None = Field(
        default=None,
        description="Ripple the sequence after pasting the timemap. Requires retimeEffect",
    )


class RemoveSilenceOptions(BaseModel):
    """Settings (``removeSilenceOptions``) for ``TimelineItem.ripple_delete_silence``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    threshold: float | None = Field(
        default=None,
        ge=-100.0,
        le=10.0,
        description="Silence threshold in dB, -100.0 to 10.0 (default: -25.0)",
    )
    preHead: int | None = Field(
        default=None, ge=0, description="Pre-head padding in frames (default: 0)"
    )
    postTail: int | None = Field(
        default=None, ge=0, description="Post-tail padding in frames (default: 0)"
    )
    minimumToStrip: int | None = Field(
        default=None,
        ge=0,
        description="Minimum silence duration in frames to strip (default: timeline FPS)",
    )
    crossFadeAudio: bool | None = Field(
        default=None, description="Add cross-fades at edit points (default: False)"
    )


class AudioLevelsInfo(BaseModel):
    """Loudness returned by ``TimelineItem.analyze_audio_levels``."""

    TruePeak: float | None = Field(
        default=None,
        description="True peak in dBFS, e.g. -4.5 (-100.0 if no level was measured)",
    )
    Integrated: float | None = Field(
        default=None,
        description="Integrated loudness in LUFS, e.g. -18.4 (-100.0 if no level was "
        "measured)",
    )


###################################
# Photo Albums (DR 21.1.2)


class PhotoExportFormat(Enum):
    """Image formats accepted by ``PhotoRenderSettings.Format``."""

    JPEG = _resolve.PHOTO_FORMAT_JPEG
    PNG = _resolve.PHOTO_FORMAT_PNG
    HEIC = _resolve.PHOTO_FORMAT_HEIC
    TIFF = _resolve.PHOTO_FORMAT_TIFF


class PhotoAutoQuality(Enum):
    """JPEG automatic quality levels accepted by ``PhotoRenderSettings.AutoQualityLevel``."""

    LEAST = _resolve.PHOTO_AUTO_QUALITY_LEAST
    LOW = _resolve.PHOTO_AUTO_QUALITY_LOW
    MEDIUM = _resolve.PHOTO_AUTO_QUALITY_MEDIUM
    HIGH = _resolve.PHOTO_AUTO_QUALITY_HIGH
    BEST = _resolve.PHOTO_AUTO_QUALITY_BEST


class PhotoTiffCompressionType(Enum):
    """TIFF compression types accepted by ``TiffCompressionType``."""

    NONE = _resolve.PHOTO_TIFF_COMPRESSION_NONE
    LZW = _resolve.PHOTO_TIFF_COMPRESSION_LZW
    ZIP = _resolve.PHOTO_TIFF_COMPRESSION_ZIP


class PhotoScaleMode(Enum):
    """Scaling modes accepted by ``PhotoRenderSettings.ScaleMode``."""

    ORIGINAL = _resolve.PHOTO_SCALE_ORIGINAL
    DIMENSIONS = _resolve.PHOTO_SCALE_DIMENSIONS
    SHORT_SIDE = _resolve.PHOTO_SCALE_SHORT_SIDE
    LONG_SIDE = _resolve.PHOTO_SCALE_LONG_SIDE
    PERCENT = _resolve.PHOTO_SCALE_PERCENT
    MEGAPIXELS = _resolve.PHOTO_SCALE_MEGAPIXELS


class PhotoResolutionUnit(Enum):
    """Resolution units accepted by ``PhotoRenderSettings.ResolutionUnit``."""

    PPI = _resolve.PHOTO_RESOLUTION_UNIT_PPI
    PPCM = _resolve.PHOTO_RESOLUTION_UNIT_PPCM


class PhotoImageOrientation(Enum):
    """Orientations accepted by ``PhotoAlbumItemProperties.ImageOrientation``."""

    DEG_0 = _resolve.PHOTO_ORIENTATION_0_DEG
    DEG_90_RIGHT = _resolve.PHOTO_ORIENTATION_90_DEG_RIGHT
    DEG_180 = _resolve.PHOTO_ORIENTATION_180_DEG
    DEG_90_LEFT = _resolve.PHOTO_ORIENTATION_90_DEG_LEFT


class PhotoCropRatio(Enum):
    """Crop ratio presets accepted by ``PhotoAlbumItemProperties.CropRatio``."""

    AS_SHOT = _resolve.PHOTO_CROP_RATIO_AS_SHOT
    CUSTOM = _resolve.PHOTO_CROP_RATIO_CUSTOM
    RATIO_16X9 = _resolve.PHOTO_CROP_RATIO_16X9
    RATIO_1X1 = _resolve.PHOTO_CROP_RATIO_1X1
    RATIO_4X5 = _resolve.PHOTO_CROP_RATIO_4X5
    RATIO_2X3 = _resolve.PHOTO_CROP_RATIO_2X3
    RATIO_4X3 = _resolve.PHOTO_CROP_RATIO_4X3


class PhotoLookType(Enum):
    """Look presets accepted by ``PhotoAlbumItemProperties.SourceLookType``."""

    DEFAULT = _resolve.PHOTO_LOOK_DEFAULT
    BW = _resolve.PHOTO_LOOK_BW
    BRIGHT = _resolve.PHOTO_LOOK_BRIGHT
    COOL = _resolve.PHOTO_LOOK_COOL
    DRAMATIC = _resolve.PHOTO_LOOK_DRAMATIC
    GOLD = _resolve.PHOTO_LOOK_GOLD
    NATURAL = _resolve.PHOTO_LOOK_NATURAL
    RICH_CONTRAST = _resolve.PHOTO_LOOK_RICH_CONTRAST
    ROSE = _resolve.PHOTO_LOOK_ROSE
    VIBRANT = _resolve.PHOTO_LOOK_VIBRANT
    WARM = _resolve.PHOTO_LOOK_WARM


class PhotoRenderSettings(BaseModel):
    """Settings for ``Project.set_photo_render_settings`` (Deliver page, photo albums).

    Settings not given keep their current value. All fields are optional; only fields
    explicitly set are sent (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    TargetDir: str | None = Field(default=None, description="Output directory path")
    CustomName: str | None = Field(
        default=None, description="Output filename prefix, supports tags"
    )
    UsePhotoAlbumName: bool | None = Field(
        default=None,
        description="Use the photo album name as the filename prefix instead of CustomName",
    )
    CustomSuffix: str | None = Field(
        default=None, description="Output filename suffix, supports tags"
    )
    FilenameDigits: int | None = Field(
        default=None,
        ge=1,
        le=10,
        description="Number of digits in the filename frame number, 1 to 10",
    )
    Format: PhotoExportFormat | None = Field(default=None, description="Image format")
    BitDepth: Literal[8, 10, 16] | None = Field(
        default=None,
        description="8 or 16 for PNG and TIFF, 8 or 10 for HEIC (HEIC on macOS only)",
    )
    ExportAlpha: bool | None = Field(
        default=None, description="Export the alpha channel (PNG and TIFF only)"
    )
    AutoQualityLevel: PhotoAutoQuality | None = Field(
        default=None,
        description="Automatic quality level (JPEG only, cannot be combined with "
        "ManualQualityPercent)",
    )
    ManualQualityPercent: int | None = Field(
        default=None,
        ge=0,
        le=100,
        description="Manual quality: JPEG 1 to 100, HEIC 0 to 100 (cannot be combined "
        "with AutoQualityLevel)",
    )
    TiffCompressionType: PhotoTiffCompressionType | None = Field(
        default=None, description="TIFF compression type (TIFF only)"
    )
    CompressionLevel: int | None = Field(
        default=None,
        ge=0,
        le=9,
        description="Compression level, 0 to 9 (PNG, and TIFF with ZIP compression)",
    )
    ScaleMode: PhotoScaleMode | None = Field(
        default=None,
        description="Scaling mode. Changing it requires the value field of the new mode",
    )
    ScaleWidth: int | None = Field(
        default=None, gt=0, description="Output width in pixels (ScaleMode DIMENSIONS)"
    )
    ScaleHeight: int | None = Field(
        default=None, gt=0, description="Output height in pixels (ScaleMode DIMENSIONS)"
    )
    ScaleShortSide: int | None = Field(
        default=None, gt=0, description="Short side in pixels (ScaleMode SHORT_SIDE)"
    )
    ScaleLongSide: int | None = Field(
        default=None, gt=0, description="Long side in pixels (ScaleMode LONG_SIDE)"
    )
    ScalePercent: int | None = Field(
        default=None,
        ge=25,
        le=100,
        description="Scale in percent, 25 to 100 (ScaleMode PERCENT)",
    )
    ScaleMegapixels: float | None = Field(
        default=None,
        gt=0,
        description="Output size in megapixels, one decimal place (ScaleMode MEGAPIXELS)",
    )
    AllowEnlarge: bool | None = Field(
        default=None,
        description="Allow scaling above the original size (not used with ORIGINAL or "
        "PERCENT)",
    )
    Resolution: int | None = Field(
        default=None,
        ge=40,
        le=3000,
        description="Resolution in the unit given by ResolutionUnit, 40 to 3000",
    )
    ResolutionUnit: PhotoResolutionUnit | None = Field(
        default=None, description="Resolution unit"
    )
    IncludeMetadata: bool | None = Field(
        default=None, description="Embed metadata in the exported image"
    )

    @model_validator(mode="after")
    def _one_quality_mode(self) -> "PhotoRenderSettings":
        if self.AutoQualityLevel is not None and self.ManualQualityPercent is not None:
            raise ValueError(
                "AutoQualityLevel and ManualQualityPercent cannot be combined"
            )
        return self


class PhotoQuickExportRenderSettings(BaseModel):
    """Settings (``presetInfo``) for ``Project.render_photos_with_quick_export``.

    ``TargetDir`` and ``CustomName`` are required. Only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    TargetDir: str = Field(description="Output directory path")
    CustomName: str = Field(description="Output filename, supports tags")
    BitDepth: Literal[8, 10, 16] | None = Field(
        default=None,
        description="8 or 16 for PNG and TIFF, 8 or 10 for HEIC (HEIC on macOS only, "
        "default: 8)",
    )
    ManualQualityPercent: int | None = Field(
        default=None,
        ge=1,
        le=100,
        description="Image quality in percent, 1 to 100 (JPEG and HEIC only, default: 80)",
    )
    TiffCompressionType: PhotoTiffCompressionType | None = Field(
        default=None, description="TIFF compression type (TIFF only, default: NONE)"
    )
    CompressionLevel: int | None = Field(
        default=None,
        ge=0,
        le=9,
        description="Compression level, 0 to 9 (PNG, and TIFF with ZIP compression, "
        "default: 0)",
    )
    ScalePercent: Literal[100, 75, 50, 25] | None = Field(
        default=None,
        description="Scale in percent: 100, 75, 50 or 25 (JPEG, PNG and HEIC only, "
        "default: 100)",
    )
    Resolution: int | None = Field(
        default=None,
        ge=40,
        le=1200,
        description="Resolution in ppi, 40 to 1200 (default: 72)",
    )
    IncludeMetadata: bool | None = Field(
        default=None, description="Embed metadata in the exported image (default: True)"
    )


class PhotoAlbumItemProperties(BaseModel):
    """Properties used by ``PhotoAlbumItem.get_properties`` / ``set_properties``.

    Field names are the exact property keys DaVinci Resolve expects. All keys and values
    are validated by DaVinci Resolve before any is applied, so either all are set or
    none is. Pixel values (Pan, Tilt, crop edges) refer to the oriented image. All fields
    are optional; only fields explicitly set are sent (use ``model_dump(exclude_none=True)``).
    """

    model_config = ConfigDict(use_enum_values=True)

    # --- Source Transform ---
    SourceTransformEnabled: bool | None = Field(
        default=None, description="Enable/disable the Source Transform filter section"
    )
    Pan: float | None = Field(
        default=None, description="-4.0*width to 4.0*width pixels"
    )
    Tilt: float | None = Field(
        default=None, description="-4.0*height to 4.0*height pixels"
    )
    ZoomX: float | None = Field(
        default=None, ge=0.01, le=100.0, description="0.01 to 100.0 (1.0 = no zoom)"
    )
    ZoomY: float | None = Field(
        default=None, ge=0.01, le=100.0, description="0.01 to 100.0 (1.0 = no zoom)"
    )
    ZoomGang: bool | None = Field(default=None, description="Link ZoomX and ZoomY")
    RotationAngle: float | None = Field(
        default=None, ge=-360.0, le=360.0, description="-360.0 to 360.0 degrees"
    )
    Pitch: float | None = Field(
        default=None, ge=-1.5, le=1.5, description="-1.5 to 1.5"
    )
    Yaw: float | None = Field(default=None, ge=-1.5, le=1.5, description="-1.5 to 1.5")
    FlipX: bool | None = Field(default=None, description="Flip horizontally")
    FlipY: bool | None = Field(default=None, description="Flip vertically")
    ImageOrientation: PhotoImageOrientation | None = Field(
        default=None, description="Image orientation"
    )

    # --- Source Cropping ---
    SourceCroppingEnabled: bool | None = Field(
        default=None, description="Enable/disable the Source Cropping filter section"
    )
    CropLeft: float | None = Field(default=None, ge=0.0, description="0.0 to width")
    CropRight: float | None = Field(default=None, ge=0.0, description="0.0 to width")
    CropTop: float | None = Field(default=None, ge=0.0, description="0.0 to height")
    CropBottom: float | None = Field(default=None, ge=0.0, description="0.0 to height")
    CropRatio: PhotoCropRatio | None = Field(
        default=None, description="Crop ratio preset"
    )
    CropLockAspectRatio: bool | None = Field(
        default=None, description="Lock the crop aspect ratio"
    )

    # --- Source Looks ---
    SourceLooksEnabled: bool | None = Field(
        default=None, description="Enable/disable the Source Looks filter section"
    )
    SourceLookType: PhotoLookType | None = Field(
        default=None, description="Look preset"
    )


###################################
# ASC CDL (DR 21.2)


class CDL(BaseModel):
    """ASC CDL values used by ``TimelineItem.get_cdl`` / ``set_cdl`` and
    ``PhotoAlbumItem.get_cdl`` / ``set_cdl``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    NodeIndex: int | None = Field(
        default=None,
        ge=1,
        description="Target node index, 1 <= NodeIndex <= total number of nodes",
    )
    Slope: str | None = Field(
        default=None,
        description='RGB slope values as a space-separated string, e.g. "0.5 0.4 0.2"',
    )
    Offset: str | None = Field(
        default=None,
        description='RGB offset values as a space-separated string, e.g. "0.4 0.3 0.2"',
    )
    Power: str | None = Field(
        default=None,
        description='RGB power values as a space-separated string, e.g. "0.6 0.7 0.8"',
    )
    Saturation: float | None = Field(
        default=None, description="Saturation value, e.g. 0.65"
    )


###################################
# Project Library (DR 21.2.1)


class ProjectLibraryInfo(BaseModel):
    """Project library connection descriptor used by ``ProjectManager``
    ``get_current_project_library``, ``get_project_library_list`` and
    ``set_current_project_library``.
    """

    ProjectLibraryType: Literal["Local", "Network", "Cloud"] | str | None = Field(
        default=None, description='"Local", "Network" or "Cloud"'
    )
    ProjectLibraryName: str | None = Field(
        default=None, description="Project library name"
    )
    IpAddress: str | None = Field(
        default=None,
        description='IP address of the Network server, e.g. "127.0.0.1" (optional)',
    )


###################################
# Clip Property Options (DR 21.2.1)


class ClipPropertyOptions(BaseModel):
    """Options for ``MediaPoolItem.get_clip_property`` (DR 21.2.1+).

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    skipEmpty: bool | None = Field(
        default=None,
        description="Omit properties with empty values from the returned dict "
        "(default: False)",
    )


###################################
# Timeline Import Options (DR 21.2.1)


class ImportTimelineOptions(BaseModel):
    """Options (``importOptions``) for ``MediaPool.import_timeline_from_file``.

    Field names match the exact camelCase keys DaVinci Resolve expects. All fields are
    optional; only fields explicitly set are sent. ``sourceClipsFolders`` accepts
    ``pybmd.folder.Folder`` instances (unwrapped automatically by
    ``MediaPool.import_timeline_from_file``) or raw Resolve folder objects.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    timelineName: str | None = Field(
        default=None,
        description="Name for the created timeline (not valid for DRT import)",
    )
    importSourceClips: bool | None = Field(
        default=None,
        description="Import source clips into media pool (default: True, not valid for DRT)",
    )
    sourceClipsPath: str | None = Field(
        default=None,
        description="Filesystem path to search for source clips if media is inaccessible",
    )
    sourceClipsFolders: list[Any] | None = Field(
        default=None,
        description="Media Pool Folder objects to search for source clips if "
        "importSourceClips is False",
    )
    interlaceProcessing: bool | None = Field(
        default=None, description="Enable interlace processing (AAF import only)"
    )
    setProjectSettings: bool | None = Field(
        default=None,
        description="Automatically set project settings to match the imported timeline "
        "(default: True) (DR 21.2.1+)",
    )


###################################
# Render Job Info (DR 21.2.1)


class RenderJobInfo(BaseModel):
    """Render job entry returned by ``Project.get_render_job_list``.

    Extra keys returned by DaVinci Resolve beyond the documented fields are preserved.
    """

    model_config = ConfigDict(extra="allow")

    JobId: str | None = Field(default=None, description="Unique job identifier")
    RenderJobName: str | None = Field(default=None, description="Job display name")
    TimelineName: str | None = Field(default=None, description="Source timeline name")
    TargetDir: str | None = Field(default=None, description="Output directory path")
    RemoteWorkstation: str | None = Field(
        default=None,
        description='Hostname of the remote render system the job targets; "" = local '
        'render, "*" = any remote system, "?" = unknown system (DR 21.2.1+)',
    )
    IsExportVideo: bool | None = Field(default=None, description="Video export enabled")
    IsExportAudio: bool | None = Field(default=None, description="Audio export enabled")
    FormatWidth: int | None = Field(default=None, description="Output width in pixels")
    FormatHeight: int | None = Field(
        default=None, description="Output height in pixels"
    )
    FrameRate: str | float | None = Field(
        default=None, description='Frame rate, e.g. "23.976"'
    )
    PixelAspectRatio: float | str | None = Field(
        default=None, description="Pixel aspect ratio"
    )
    MarkIn: int | None = Field(default=None, description="Mark in frame")
    MarkOut: int | None = Field(default=None, description="Mark out frame")
    AudioBitDepth: int | None = Field(
        default=None, description="Audio bit depth, e.g. 16, 24"
    )
    AudioSampleRate: int | None = Field(
        default=None, description="Audio sample rate, e.g. 48000"
    )
    ExportAlpha: bool | None = Field(
        default=None, description="Alpha channel export enabled"
    )
    AlphaMode: int | None = Field(
        default=None,
        description="0 = Premultiplied, 1 = Straight (set when ExportAlpha is True)",
    )
    OutputFilename: str | None = Field(default=None, description="Output file name(s)")
    RenderMode: str | None = Field(
        default=None, description='"Single clip" or "Individual clips"'
    )
    RenderAtSourceResolution: bool | None = Field(
        default=None,
        description="Render at source resolution enabled (DR 21.2.1+)",
    )
    DisableSizingAndBlankingOutput: bool | None = Field(
        default=None,
        description="Sizing and blanking output disabled (DR 21.2.1+)",
    )
    FlatPass: int | float | None = Field(
        default=None,
        description="Flat pass mode: 0 = Off, 1 = With clip settings, 2 = Always on "
        "(DR 21.2.1+)",
    )
    PresetName: str | None = Field(default=None, description="Render preset name")
    VideoFormat: str | None = Field(
        default=None, description='Video format name, e.g. "QuickTime"'
    )
    VideoCodec: str | None = Field(default=None, description="Video codec name")
    AudioCodec: str | None = Field(default=None, description="Audio codec name")
    EncodingProfile: str | None = Field(
        default=None, description='Encoding profile, e.g. "Main10"'
    )
    MultiPassEncode: bool | None = Field(
        default=None, description="Multi-pass encoding enabled"
    )
    NetworkOptimization: bool | None = Field(
        default=None, description="Network optimization enabled"
    )
    UploadStatus: str | None = Field(
        default=None, description="Upload status, if applicable"
    )
    ClipStartFrame: int | None = Field(
        default=None, description="Clip start frame number"
    )
    TimelineStartTimecode: str | None = Field(
        default=None, description='Timeline start timecode, e.g. "01:00:00:00"'
    )
    ReplaceExistingFilesInPlace: bool | None = Field(
        default=None, description="Replace existing files when rendering"
    )
    PhotoAlbumName: str | None = Field(
        default=None, description="Source photo album name"
    )
    PhotoCount: int | None = Field(default=None, description="Number of photos")
    PhotoFormat: str | None = Field(
        default=None, description='Photo image format name, e.g. "JPEG"'
    )
    PhotoScaleMode: int | float | None = Field(
        default=None, description="Photo scaling mode"
    )
    PhotoScaleWidth: int | None = Field(
        default=None,
        description="Photo width in pixels when PhotoScaleMode is PHOTO_SCALE_DIMENSIONS",
    )
    PhotoScaleHeight: int | None = Field(
        default=None,
        description="Photo height in pixels when PhotoScaleMode is PHOTO_SCALE_DIMENSIONS",
    )
    PhotoScaleShortSide: int | None = Field(
        default=None,
        description="Photo short side in pixels when PhotoScaleMode is PHOTO_SCALE_SHORT_SIDE",
    )
    PhotoScaleLongSide: int | None = Field(
        default=None,
        description="Photo long side in pixels when PhotoScaleMode is PHOTO_SCALE_LONG_SIDE",
    )
    PhotoScalePercent: int | None = Field(
        default=None,
        description="Photo scale in percent when PhotoScaleMode is PHOTO_SCALE_PERCENT",
    )
    PhotoScaleMegapixels: float | None = Field(
        default=None,
        description="Photo size in megapixels when PhotoScaleMode is PHOTO_SCALE_MEGAPIXELS",
    )
    PhotoAllowEnlarge: bool | None = Field(
        default=None, description="Photo scaling above original allowed"
    )
    PhotoResolution: int | None = Field(
        default=None, description="Photo resolution value"
    )
    PhotoResolutionUnit: int | float | None = Field(
        default=None, description="Photo resolution unit"
    )


###################################
# Compound Clip, Markers & Marks (DR 21.2.2)

MarkerColorName = Literal[
    "Blue",
    "Cyan",
    "Green",
    "Yellow",
    "Red",
    "Pink",
    "Purple",
    "Fuchsia",
    "Rose",
    "Lavender",
    "Sky",
    "Mint",
    "Lemon",
    "Sand",
    "Cocoa",
    "Cream",
]

MarkType = Literal["video", "audio", "all"]


class CompoundClipOptions(BaseModel):
    """Options (``clipInfo``) for ``Timeline.create_compound_clip`` and
    ``CompoundClip.create_compound_clip``.

    All fields are optional; only fields explicitly set are sent
    (use ``model_dump(exclude_none=True)``).
    """

    startTimecode: str | None = Field(
        default=None,
        description='Start timecode, e.g. "00:00:00:00"',
    )
    name: str | None = Field(
        default=None,
        description="Compound clip name",
    )


class MarkInOutRange(BaseModel):
    """In/out frame range for video or audio marks."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    in_: int | None = Field(
        default=None,
        alias="in",
        description="In-point frame offset relative to start, e.g. 10",
    )
    out: int | None = Field(
        default=None,
        description="Out-point frame offset relative to start, e.g. 320",
    )

    def __bool__(self) -> bool:
        return self.in_ is not None or self.out is not None


class MarkInOut(BaseModel):
    """In/out mark ranges returned by ``Timeline.get_mark_in_out``,
    ``MediaPoolItem.get_mark_in_out`` and ``CompoundClip.get_mark_in_out``.

    ``video`` and ``audio`` are ``None`` when the respective marks are not set
    (empty dicts returned by Resolve are normalized to ``None``).
    Evaluates to ``False`` in boolean contexts when neither range is set.
    """

    model_config = ConfigDict(extra="allow")

    video: MarkInOutRange | None = Field(
        default=None, description="Video mark in/out range"
    )
    audio: MarkInOutRange | None = Field(
        default=None, description="Audio mark in/out range"
    )

    @field_validator("video", "audio", mode="before")
    @classmethod
    def _empty_dict_to_none(cls, value: Any) -> Any:
        if isinstance(value, dict) and not value:
            return None
        return value

    def __bool__(self) -> bool:
        return bool(self.video) or bool(self.audio)


class MarkerInfo(BaseModel):
    """Marker metadata returned by ``get_markers`` and
    ``get_marker_by_custom_data`` on ``Timeline``, ``TimelineItem``,
    ``MediaPoolItem`` and ``CompoundClip``.

    Extra keys returned by DaVinci Resolve beyond the documented fields are
    preserved.
    """

    model_config = ConfigDict(extra="allow")

    color: MarkerColorName | str | None = Field(
        default=None, description='Marker color name, e.g. "Blue", "Green"'
    )
    duration: int | None = Field(
        default=None, description="Marker duration in frames, e.g. 1"
    )
    note: str | None = Field(default=None, description="Marker text note")
    name: str | None = Field(default=None, description='Marker name, e.g. "Marker 1"')
    customData: str | None = Field(
        default=None,
        description="Custom data field not exposed via UI",
    )
