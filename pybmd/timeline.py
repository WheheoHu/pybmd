from enum import Enum
from typing import TYPE_CHECKING, Dict, List, Optional


if TYPE_CHECKING:
    from pybmd.export_type import Timeline_Export_Subtype, Timeline_Export_Type
    from pybmd.settings import (
        AutoAlignOptions,
        AutoCaptionSettings,
        CompoundClipOptions,
        ExportFrameOptions,
        ExportFrameResult,
        ExportThumbnailsOptions,
        ExportThumbnailsResult,
        MarkInOut,
        MarkType,
        MarkerColorName,
        MarkerInfo,
        NormalizeAudioOptions,
        OutputBlanking,
        TimelineItemPosition,
        ThumbnailFrame,
    )


from pybmd._wrapper_base import WrapperBase
from pybmd.decorators import requires_resolve_version, minimum_resolve_version
from pybmd.media_pool_item import MediaPoolItem
from pybmd.gallery_still import GalleryStill
from pybmd.graph import Graph

from pybmd.timeline_item import TimelineItem


from dataclasses import dataclass
from dataclasses import asdict


@dataclass
class ImportOptions:
    """Docstring for ImportOptions."""

    # specifies a filesystem path to search for source clips if the media is inaccessible
    # in their original path and if "ignoreFileExtensionsWhenMatching" is True
    sourceClipsPath: str = ""

    # list of Media Pool folder objects to search for source clips if the media is not present in current folder
    sourceClipsFolders: str = ""

    autoImportSourceClipsIntoMediaPool: bool = True
    ignoreFileExtensionsWhenMatching: bool = False
    linkToSourceCameraFiles: bool = False
    useSizingInfo: bool = False
    importMultiChannelAudioTracksAsLinkedGroups: bool = False
    insertAdditionalTracks: bool = True
    insertWithOffset: str = "00:00:00:00"


class TrackType(Enum):
    """docstring for TrackTpye."""

    AUDIO_TRACK = "audio"
    VIDEO_TRACK = "video"
    SUBTITLE_TRACK = "subtitle"


class OptionalSubTrackType(Enum):
    """OptionalSubTrackType is required for TrackType is AUDIO_TRACK"""

    MONO = "mono"
    STEREO = "stereo"
    FP1 = "5.1"
    FP1_FILM = "5.1film"
    SP1 = "7.1"
    SP1_FILM = "7.1film"
    ADAPTIVE_1 = "adaptive1"
    ADAPTIVE_2 = "adaptive2"
    ADAPTIVE_3 = "adaptive3"
    ADAPTIVE_4 = "adaptive4"
    ADAPTIVE_5 = "adaptive5"
    ADAPTIVE_6 = "adaptive6"
    ADAPTIVE_7 = "adaptive7"
    ADAPTIVE_8 = "adaptive8"
    ADAPTIVE_9 = "adaptive9"
    ADAPTIVE_10 = "adaptive10"
    ADAPTIVE_11 = "adaptive11"
    ADAPTIVE_12 = "adaptive12"
    ADAPTIVE_13 = "adaptive13"
    ADAPTIVE_14 = "adaptive14"
    ADAPTIVE_15 = "adaptive15"
    ADAPTIVE_16 = "adaptive16"
    ADAPTIVE_17 = "adaptive17"
    ADAPTIVE_18 = "adaptive18"
    ADAPTIVE_19 = "adaptive19"
    ADAPTIVE_20 = "adaptive20"
    ADAPTIVE_21 = "adaptive21"
    ADAPTIVE_22 = "adaptive22"
    ADAPTIVE_23 = "adaptive23"
    ADAPTIVE_24 = "adaptive24"
    # Added in DR 20.3.0
    ADAPTIVE_25 = "adaptive25"
    ADAPTIVE_26 = "adaptive26"
    ADAPTIVE_27 = "adaptive27"
    ADAPTIVE_28 = "adaptive28"
    ADAPTIVE_29 = "adaptive29"
    ADAPTIVE_30 = "adaptive30"
    ADAPTIVE_31 = "adaptive31"
    ADAPTIVE_32 = "adaptive32"
    ADAPTIVE_33 = "adaptive33"
    ADAPTIVE_34 = "adaptive34"
    ADAPTIVE_35 = "adaptive35"
    ADAPTIVE_36 = "adaptive36"


def _unwrap_track_type(track_type: TrackType | str) -> str:
    return track_type.value if isinstance(track_type, TrackType) else track_type


def timeline_item_class_list_transfer(timeline_item_list: List[TimelineItem]) -> list:
    timeline_item_trans_list = []

    for timeline_item in timeline_item_list:
        timeline_item_trans_list.append(timeline_item._timeline_item)

    return timeline_item_trans_list


class Timeline(WrapperBase):
    """Timeline Object"""

    def __init__(self, timeline):
        super(Timeline, self).__init__(timeline)
        self._timeline = self._object

    def __repr__(self) -> str:
        return f"Timeline: {self.get_name()}"

    def add_marker(
        self,
        frame_id: int,
        color: "MarkerColorName | str",
        name: str,
        note: str,
        duration: int,
        custom_data: Optional[str] = None,
    ) -> bool:
        """Creates a new marker at given frameId position and with given marker information.

        Args:
            frame_id (int): frame position of the marker.
            color (MarkerColorName | str): color of the marker.
            name (str): name of the marker.
            note (str): note of the marker.
            duration (int): duration of the marker, count by frames.
            custom_data (str, optional): optional custom data attached to the marker.
                Defaults to None.

        Returns:
            bool: True if successful, False otherwise.
        """
        if custom_data is None:
            return self._timeline.AddMarker(frame_id, color, name, note, duration)
        return self._timeline.AddMarker(
            frame_id, color, name, note, duration, custom_data
        )

    # REMOVE at DR19.1.0
    # def apply_grade_from_drx(
    #     self, path: str, grade_mode: int, timeline_items: List[TimelineItem]
    # ) -> bool:
    #     """Loads a still from given file path (string) and applies grade to Timeline Items with gradeMode (int)

    #     Args:
    #         path (str): still file path.
    #         grade_mode (int): 0 - "No keyframes", 1 - "Source Timecode aligned", 2 - "Start Frames aligned".
    #         timeline_items (List[TimelineItem]): timeline items to apply grade to.

    #     Returns:
    #         bool: True if successful, False otherwise.
    #     """
    #     return self._timeline.ApplyGradeFromDRX(str(path), grade_mode, timeline_items)

    def create_compound_clip(
        self,
        timeline_items: List[TimelineItem],
        clipinfo: "CompoundClipOptions | dict | None" = None,
    ) -> Optional[TimelineItem]:
        """Creates a compound clip of input TimelineItems with an optional clipInfo map.

        Args:
            timeline_items (List[TimelineItem]): TimelineItems to create compound clip from.
            clipinfo (CompoundClipOptions | dict, optional): optional compound clip
                options (e.g. ``CompoundClipOptions(startTimecode="00:00:00:00",
                name="Compound Clip 1")``). Defaults to None.

        Returns:
            TimelineItem | None: created timeline item, or None on failure.
        """
        raw_items = timeline_item_class_list_transfer(timeline_items)
        if clipinfo is None:
            result = self._timeline.CreateCompoundClip(raw_items)
        else:
            if not isinstance(clipinfo, dict):
                clipinfo = clipinfo.model_dump(exclude_none=True)
            result = self._timeline.CreateCompoundClip(raw_items, clipinfo)
        if result is None:
            return None
        return TimelineItem(timeline_item=result)

    def create_fusion_clip(self, timeline_items: List[TimelineItem]) -> TimelineItem:
        """Creates a Fusion clip of input timeline items.

        Args:
            timeline_items (List[TimelineItem]): timeline items to create fusion clip from.

        Returns:
            TimelineItem: created timeline item.
        """
        return TimelineItem(
            timeline_item=self._timeline.CreateFusionClip(
                timeline_item_class_list_transfer(timeline_items)
            )
        )

    def delete_marker_at_frame(self, frame_num: int) -> bool:
        """Deletes the timeline marker at the given frame number."""
        return self._timeline.DeleteMarkerAtFrame(frame_num)

    def delete_marker_by_custom_data(self, custom_data: str) -> bool:
        """Delete first matching marker with specified custom_data."""
        return self._timeline.DeleteMarkerByCustomData(custom_data)

    def delete_marker_by_color(self, color: str) -> bool:
        """Deletes all timeline markers of the specified color.
        An "All" argument is supported and deletes all timeline markers.
        """
        # The API is DeleteMarkersByColor. pybmd used to call DeleteMarkerByColor,
        # which does not exist, so this method raised "'NoneType' object is not callable".
        return self._timeline.DeleteMarkersByColor(color)

    def delete_markers_by_color(self, color: str) -> bool:
        """Deletes all timeline markers of the specified color.

        Alias for :meth:`delete_marker_by_color` matching Resolve's
        ``DeleteMarkersByColor`` name. ``"All"`` deletes all markers.
        """
        return self._timeline.DeleteMarkersByColor(color)

    def duplicate_timeline(self, timeline_name: str) -> "Timeline":
        """Duplicates the timeline and returns the created timeline,
        with the (optional) timelineName, on success.
        """
        return Timeline(timeline=self._timeline.DuplicateTimeline(timeline_name))

    def export(
        self,
        file_name: str,
        export_type: "Timeline_Export_Type",
        export_subtype: "Timeline_Export_Subtype | None" = None,
    ) -> bool:
        """Exports timeline to 'fileName' as per input exportType & exportSubtype format.

        # file_name should be a path, not a file name.

        # eg. file_path=os.path.join(os.path.expanduser("~"), "Desktop/Temp/sampleExp.drt")

        #     timeline.export(file_path,LOCAL_RESOLVE.EXPORT_DRT)
        """
        if export_subtype is None:
            return self._timeline.Export(file_name, export_type.value)
        return self._timeline.Export(file_name, export_type.value, export_subtype.value)

    def get_current_clip_thumbnail_image(self) -> dict:
        """Returns a dict (keys "width", "height", "format" and "data") with data containing raw thumbnail image data
        (RGB 8-bit image data encoded in base64 format) for current media in the Color Page.
        """
        return self._timeline.GetCurrentClipThumbnailImage()

    def get_current_timecode(self) -> str:
        """Returns a string timecode representation for the current playhead position,
        while on Cut, Edit, Color, Fairlight and Deliver pages.
        """
        return self._timeline.GetCurrentTimecode()

    def get_current_video_item(self) -> TimelineItem:
        """Returns the current video timeline item."""
        return TimelineItem(self._timeline.GetCurrentVideoItem())

    def get_end_frame(self) -> int:
        """Returns the frame number at the end of timeline."""
        return self._timeline.GetEndFrame()

    def get_item_list_in_track(
        self, track_type: TrackType | str, index: int
    ) -> List[TimelineItem]:
        """Returns a list of timeline items on that track.

        Args:
            track_type (TrackType | str): track type.
            index (int): track index.

        Returns:
            List[TimelineItem]: timeline items on that track.
        """
        items = (
            self._timeline.GetItemListInTrack(_unwrap_track_type(track_type), index)
            or []
        )
        return [TimelineItem(timeline_item) for timeline_item in items]

    def get_marker_by_custom_data(self, custom_data: str) -> Optional["MarkerInfo"]:
        """Returns marker info for the first matching marker with specified customData.

        Returns:
            MarkerInfo | None: matching marker info, or None if not found
        """
        from pybmd.settings import MarkerInfo

        info = self._timeline.GetMarkerByCustomData(custom_data)
        if not info:
            return None
        return MarkerInfo(**info)

    def get_marker_custom_data(self, frame_id: int) -> str:
        """Returns customData string for the marker at given frameId position."""
        return self._timeline.GetMarkerCustomData(frame_id)

    def get_markers(self) -> Dict[int, "MarkerInfo"]:
        """Returns a dict (frameId -> MarkerInfo) of all markers on the timeline.

        Returns:
            Dict[int, MarkerInfo]: mapping of integer frame offset to :class:`~pybmd.settings.MarkerInfo`
        """
        from pybmd.settings import MarkerInfo

        markers = self._timeline.GetMarkers() or {}
        return {int(frame_id): MarkerInfo(**info) for frame_id, info in markers.items()}

    def get_name(self) -> str:
        """Returns the name of the timeline."""
        return self._timeline.GetName()

    @requires_resolve_version(
        deprecated_in="21.1.0",
        moved_to="Timeline.get_settings",
        notes="Use get_settings() and index into the returned dict instead",
    )
    def get_setting(self, setting_name: str = "") -> str:
        """Returns value of timeline setting (indicated by settingName : string).

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, use
            :meth:`get_settings` and index into the returned dict instead.
        """
        return self._timeline.GetSetting(setting_name)

    def get_start_frame(self) -> int:
        """Returns the frame number at the start of timeline."""
        return self._timeline.GetStartFrame()

    def get_track_count(self, track_type: TrackType | str) -> int:
        """Returns the number of tracks for the given trackType ("audio", "video" or "subtitle")."""
        return self._timeline.GetTrackCount(_unwrap_track_type(track_type))

    def get_track_name(self, track_type: TrackType | str, track_index: int) -> str:
        """Returns the track name for track indicated by trackType ("audio", "video" or "subtitle") and trackIndex.

        Args:
            track_type (TrackType | str): Track type.
            track_index (int): 1 <= trackIndex <= GetTrackCount(trackType)

        Returns:
            str: track name.
        """
        return self._timeline.GetTrackName(_unwrap_track_type(track_type), track_index)

    def grab_all_stills(self, still_frame_source: int) -> List[GalleryStill]:
        """Grabs stills from all the clips of the timeline and returns a list of GalleryStill objects.

        Args:
            still_frame_source (int): 1 - First frame, 2 - Middle frame

        Returns:
            List[GalleryStill]: List of GalleryStill objects containing grabbed stills.
        """

        return [
            GalleryStill(gallery_still)
            for gallery_still in self._timeline.GrabAllStills(still_frame_source)
        ]

    def grab_still(self) -> GalleryStill:
        """Grabs still from the current video clip. Returns a GalleryStill object."""
        return GalleryStill(self._timeline.GrabStill())

    # TODO test this
    def import_into_timeline(
        self, file_path: str, import_options: ImportOptions
    ) -> bool:
        """Imports timeline items from an AAF file and optional importOptions dict into the timeline,

        Args:
            file_path (str): file path.
            import_options (ImportOptions): ImportOptions object.

        Returns:
            bool: true if successful, false otherwise.
        """
        return self._timeline.ImportIntoTimeline(file_path, asdict(import_options))

    def insert_fusion_generator_into_timeline(
        self, generator_name: str
    ) -> TimelineItem:
        """Inserts a Fusion generator (indicated by generatorName : string) into the timeline."""
        return TimelineItem(
            self._timeline.InsertFusionGeneratorIntoTimeline(generator_name)
        )

    def insert_fusion_title_into_timeline(self, title_name: str) -> TimelineItem:
        """Inserts a Fusion title (indicated by titleName : string) into the timeline."""
        return TimelineItem(self._timeline.InsertFusionTitleIntoTimeline(title_name))

    def insert_generator_into_timeline(self, generator_name: str) -> TimelineItem:
        """Inserts a generator (indicated by generatorName : string) into the timeline."""
        return TimelineItem(self._timeline.InsertGeneratorIntoTimeline(generator_name))

    def insert_oFX_generator_into_timeline(self, generator_name: str) -> TimelineItem:
        """Inserts an OFX generator (indicated by generatorName : string) into the timeline."""
        return TimelineItem(
            self._timeline.InsertOFXGeneratorIntoTimeline(generator_name)
        )

    def insert_title_into_timeline(self, title_name: str) -> TimelineItem:
        """Inserts a title (indicated by titleName : string) into the timeline."""
        return TimelineItem(self._timeline.InsertTitleIntoTimeline(title_name))

    def set_current_timecode(self, tiemcode: str) -> bool:
        """Sets current playhead position from input timecode for Cut, Edit, Color, Fairlight and Deliver pages."""
        return self._timeline.SetCurrentTimecode(tiemcode)

    def set_name(self, timeline_name) -> bool:
        """Sets the timeline name if timelineName (string) is unique. Returns True if successful."""
        return self._timeline.SetName(timeline_name)

    # TODO setting_name to data class
    @requires_resolve_version(
        deprecated_in="21.1.0",
        moved_to="Timeline.set_settings",
        notes="Use set_settings({setting_name: setting_value}) instead",
    )
    def set_setting(self, setting_name: str, setting_value: str) -> bool:
        """Sets timeline setting

        Args:
            setting_name (str): Setting name.
            setting_value (str): Setting value.

        Returns:
            bool: True if successful, False otherwise.

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, use
            ``set_settings({setting_name: setting_value})`` instead.
        """
        return self._timeline.SetSetting(setting_name, setting_value)

    def set_track_name(
        self, track_type: TrackType | str, track_index: int, name: str
    ) -> bool:
        """Sets the track name (string) for track indicated by trackType and trackIndex.

        Args:
            track_type (TrackType | str): TrackType object or track type string.
            track_index (int): 1 <= trackIndex <= GetTrackCount(trackType).
            name (str): track name.

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline.SetTrackName(
            _unwrap_track_type(track_type), track_index, name
        )

    def update_marker_custom_data(self, frame_id: int, custom_data: str) -> bool:
        """Updates customData (string) for the marker at given frameId position.
        CustomData is not exposed via UI and is useful for scripting developer to attach any user specific data to markers.
        """
        return self._timeline.UpdateMarkerCustomData(frame_id, custom_data)

    #######################################################################################################################
    # Add at DR18.0.0
    @minimum_resolve_version("18.0.0")
    def set_start_timecode(self, timecode: str) -> bool:
        """Set the start timecode of the timeline to the string 'timecode'. Returns true when the change is successful, false otherwise."""
        return self._timeline.SetStartTimecode(timecode)

    @minimum_resolve_version("18.0.0")
    def get_start_timecode(self) -> str:
        """Returns the start timecode for the timeline."""
        return self._timeline.GetStartTimecode()

    @minimum_resolve_version("18.0.0")
    def insert_fusion_composition_into_timeline(self) -> TimelineItem:
        """Inserts a Fusion composition into the timeline.Returns a TimelineItem object."""
        return TimelineItem(self._timeline.InsertFusionCompositionIntoTimeline())

    @minimum_resolve_version("18.0.0")
    def get_unique_id(self) -> str:
        """Returns a unique ID for the timeline"""
        return self._timeline.GetUniqueId()

    ##############################################################################################################################
    # Add at DR18.5.0
    @minimum_resolve_version("18.5.0")
    def add_track(
        self,
        track_type: TrackType | str,
        track_options: OptionalSubTrackType | Dict | str | None = None,
    ) -> bool:
        """Adds track of trackType ("video", "subtitle", "audio").
        Second argument track_options is optional for "video" and "subtitle", and
        required for "audio".

        Args:
            track_type (TrackType | str): track type
            track_options (OptionalSubTrackType | dict | str, optional): optional
                sub-track type or options dict (e.g. ``OptionalSubTrackType.STEREO``,
                ``"stereo"``, or ``{"audioType": "stereo", "index": 1}``). Defaults to None.

        Returns:
            bool: True if successful, False otherwise.
        """
        resolved_type = _unwrap_track_type(track_type)
        if track_options is None:
            return self._timeline.AddTrack(resolved_type)
        if isinstance(track_options, OptionalSubTrackType):
            return self._timeline.AddTrack(resolved_type, track_options.value)
        return self._timeline.AddTrack(resolved_type, track_options)

    @minimum_resolve_version("18.5.0")
    def delete_track(self, track_type: TrackType | str, track_index: int) -> bool:
        """Deletes track of trackType ("video", "subtitle", "audio") and given trackIndex.

        Args:
            track_type (TrackType | str): track type
            track_index (int): track index. 1 <= track_index <= get_track_count(track_type).

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline.DeleteTrack(_unwrap_track_type(track_type), track_index)

    @minimum_resolve_version("18.5.0")
    def set_track_enable(
        self, track_type: TrackType | str, track_index: int, is_enable: bool
    ) -> bool:
        """Enables/Disables track with given trackType and trackIndex.

        Args:
            track_type (TrackType | str): trackType is one of {"audio", "video", "subtitle"}
            track_index (int): 1 <= trackIndex <= GetTrackCount(trackType).
            is_enable (bool): enable state

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline.SetTrackEnable(
            _unwrap_track_type(track_type), track_index, is_enable
        )

    @minimum_resolve_version("18.5.0")
    def get_is_track_enabled(
        self, track_type: TrackType | str, track_index: int
    ) -> bool:
        """Returns True if track with given trackType and trackIndex is enabled.

        Args:
            track_type (TrackType | str): trackType is one of {"audio", "video", "subtitle"}
            track_index (int): 1 <= trackIndex <= GetTrackCount(trackType).

        Returns:
            bool: Returns True if track with given trackType and trackIndex is enabled and False otherwise.
        """
        return self._timeline.GetIsTrackEnabled(
            _unwrap_track_type(track_type), track_index
        )

    @minimum_resolve_version("18.5.0")
    def set_track_lock(
        self, track_type: TrackType | str, track_index: int, is_locked: bool
    ) -> bool:
        """Locks/Unlocks track with given trackType and trackIndex.

        Args:
            track_type (TrackType | str): trackType is one of {"audio", "video", "subtitle"}
            track_index (int): 1 <= trackIndex <= GetTrackCount(trackType).
            is_locked (bool): lock state

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline.SetTrackLock(
            _unwrap_track_type(track_type), track_index, is_locked
        )

    @minimum_resolve_version("18.5.0")
    def get_is_track_locked(
        self, track_type: TrackType | str, track_index: int
    ) -> bool:
        """Returns True if track with given trackType and trackIndex is locked and False otherwise.

        Args:
            track_type (TrackType | str): trackType is one of {"audio", "video", "subtitle"}
            track_index (int): 1 <= trackIndex <= GetTrackCount(trackType).

        Returns:
            bool: Returns True if track with given trackType and trackIndex is locked and False otherwise.
        """
        return self._timeline.GetIsTrackLocked(
            _unwrap_track_type(track_type), track_index
        )

    @minimum_resolve_version("18.5.0")
    def delete_clips(
        self, timeline_items: List[TimelineItem], ripple_delete: bool = False
    ) -> bool:
        """Deletes specified TimelineItems from the timeline

        Args:
            timeline_items (List[TimelineItem]): specified TimelineItems
            ripple_delete (bool): performing ripple delete if the second argument is True.

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline.DeleteClips(
            [timeline_item._timeline_item for timeline_item in timeline_items],
            ripple_delete,
        )

    @minimum_resolve_version("18.5.0")
    def set_clips_linked(
        self, timeline_items: List[TimelineItem], is_linked: bool
    ) -> bool:
        """Links or unlinks the specified TimelineItems depending on second argument.

        Args:
            timeline_items (List[TimelineItem]): specified TimelineItems
            is_linked (bool): Links or unlinks the specified TimelineItems

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline.SetClipsLinked(
            [timeline_item._timeline_item for timeline_item in timeline_items],
            is_linked,
        )

    @minimum_resolve_version("18.5.0")
    @requires_resolve_version(added_in="18.6.4")
    def create_subtitles_from_audio(
        self, auto_caption_settings: "AutoCaptionSettings | None" = None
    ) -> bool:
        # Modified at DR 18.6.4
        """Creates subtitles from audio for the timeline.

        Since DaVinci Resolve 21.1.1 this is non-blocking: it returns once the job has
        started. Poll ``Project.get_create_subtitles_from_audio_status`` for progress.

        Args:
            auto_caption_settings (AutoCaptionSettings, optional): caption settings.
                DaVinci Resolve uses its defaults when omitted. Defaults to None.

        Returns:
            bool: Returns True on success, False otherwise.

        Raises:
            APIVersionError: If Resolve version < 18.6.4

        Version:
            Modified in DaVinci Resolve 18.6.4
        """
        if auto_caption_settings is None:
            return self._timeline.CreateSubtitlesFromAudio()
        return self._timeline.CreateSubtitlesFromAudio(
            auto_caption_settings.model_dump()
        )

    @minimum_resolve_version("18.5.0")
    def detect_scene_cuts(self) -> bool:
        """Detects and makes scene cuts along the timeline.

        Since DaVinci Resolve 21.1.1 this is non-blocking: it returns once the job has
        started. Poll ``Project.get_detect_scene_cuts_status`` for progress.

        Returns:
            bool: Returns True if successful, False otherwise.
        """
        return self._timeline.DetectSceneCuts()

    ##############################################################################################################################
    # Add at DR18.6.4
    @minimum_resolve_version("18.6.4")
    def convert_timeline_to_stereo(self) -> bool:
        """Converts timeline to stereo.

        Returns:
            bool: Returns True if successful; False otherwise.
        """
        return self._timeline.ConvertTimelineToStereo()

    ##############################################################################################################################
    # Add at DR 19.0.0

    @requires_resolve_version(added_in="19.0.0")
    def get_node_graph(self) -> Graph:
        """Returns the timeline's node graph object.

        Returns:
            Graph: timeline's node graph object.

        Raises:
            APIVersionError: If Resolve version < 19.0.0

        Version:
            Added in DaVinci Resolve 19.0.0
        """
        return Graph(self._timeline.GetNodeGraph())

    @requires_resolve_version(added_in="19.0.0")
    def analyze_dolby_vision(
        self, timeline_item_list: List[TimelineItem] = list(), analysis_type=None
    ) -> bool:
        """Analyzes Dolby Vision on clips present on the timeline.

        Args:
            timeline_item_list (List[TimelineItem]): if timeline_item_list is empty, analysis performed on all items. Else, analysis performed on timeline_item_list only.
            analysis_type (): set analysisType to resolve.DLB_BLEND_SHOTS for blend setting

        Returns:
            bool: Returns True if analysis start is successful; False otherwise.
        """
        return self._timeline.AnalyzeDolbyVision(timeline_item_list, analysis_type)

    ##############################################################################################################################
    # Add at DR 19.0.1
    @requires_resolve_version(added_in="19.0.1")
    def get_track_sub_type(
        self, track_index: int, track_type: TrackType | str = "audio"
    ) -> str:
        """Returns an audio track's format subtype.

        Args:
            track_index (int): 1 <= track_index <= GetTrackCount(trackType)
            track_type (TrackType | str, optional): Defaults to "audio".

        Returns:
            str: audio track's format, value is one of {"mono", "stereo", "5.1", "5.1film", "7.1", "7.1film", "adaptive1", ... , "adaptive36"}

        Raises:
            APIVersionError: If Resolve version < 19.0.1

        Version:
            Added in DaVinci Resolve 19.0.1
        """
        return self._timeline.GetTrackSubType(
            _unwrap_track_type(track_type), track_index
        )

    ##############################################################################################################################
    # Add at DR 19.1.0
    @requires_resolve_version(added_in="19.1.0")
    def get_media_pool_item(self) -> "MediaPoolItem":
        """
        Returns:
            MediaPoolItem: Returns the media pool item corresponding to the timeline

        Raises:
            APIVersionError: If Resolve version < 19.1.0

        Version:
            Added in DaVinci Resolve 19.1.0
        """
        return MediaPoolItem(self._timeline.GetMediaPoolItem())

    @requires_resolve_version(added_in="19.1.0")
    def get_mark_in_out(self) -> "MarkInOut":
        """Gets the in/out marks set on the timeline.

        Returns:
            MarkInOut: model with ``video`` and ``audio`` :class:`~pybmd.settings.MarkInOutRange`
                fields (``None`` when unset; evaluates to ``False`` when neither is set)
        """
        from pybmd.settings import MarkInOut

        return MarkInOut(**(self._timeline.GetMarkInOut() or {}))

    @requires_resolve_version(added_in="19.1.0")
    def set_mark_in_out(
        self, mark_in: int, mark_out: int, mark_type: "MarkType | str" = "all"
    ) -> bool:
        """Sets mark in/out points on the timeline.

        Args:
            mark_in (int): Frame number for in point
            mark_out (int): Frame number for out point
            mark_type (MarkType | str, optional): Type of mark to set - "video", "audio" or "all". Defaults to "all".

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline.SetMarkInOut(mark_in, mark_out, mark_type)

    @requires_resolve_version(added_in="19.1.0")
    def clear_mark_in_out(self, mark_type: "MarkType | str" = "all") -> bool:
        """Clears mark in/out points from the timeline.

        Args:
            mark_type (MarkType | str, optional): Type of marks to clear - "video", "audio" or "all". Defaults to "all".

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline.ClearMarkInOut(mark_type)

    ##############################################################################################################################
    # Add at DR 20.1.0

    @requires_resolve_version(added_in="20.1.0")
    def get_voice_isolation_state(self, track_index: int) -> dict:
        """Returns the Voice Isolation State for the given audio track.

        Args:
            track_index (int): Track index. 1 <= track_index <= GetTrackCount("audio")

        Returns:
            dict: Dictionary with keys {'isEnabled': bool, 'amount': int}.
                  amount is in range of [0, 100]

        Raises:
            APIVersionError: If Resolve version < 20.1.0

        Version:
            Added in DaVinci Resolve 20.1.0
        """
        return self._timeline.GetVoiceIsolationState(track_index)

    @requires_resolve_version(added_in="20.1.0")
    def set_voice_isolation_state(
        self, track_index: int, voice_isolation_state: dict
    ) -> bool:
        """Sets Voice Isolation state of audio track with given track index.

        Args:
            track_index (int): Track index. 1 <= track_index <= GetTrackCount("audio")
            voice_isolation_state (dict): Dictionary with keys {'isEnabled': bool, 'amount': int}.
                                         amount must be in range of [0, 100]

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 20.1.0

        Version:
            Added in DaVinci Resolve 20.1.0
        """
        return self._timeline.SetVoiceIsolationState(track_index, voice_isolation_state)

    ##############################################################################################################################
    # Add at DR 21.0.4

    @requires_resolve_version(added_in="21.0.4")
    def get_selected_clips(self) -> List[TimelineItem]:
        """Returns the currently selected timeline items.

        Since DaVinci Resolve 21.2.1 this also returns selected transitions.

        Returns:
            List[TimelineItem]: the currently selected timeline items

        Raises:
            APIVersionError: If Resolve version < 21.0.4

        Version:
            Added in DaVinci Resolve 21.0.4
        """
        selected_clips = self._timeline.GetSelectedClips()
        if not selected_clips:
            return []
        return [TimelineItem(timeline_item) for timeline_item in selected_clips]

    ##############################################################################################################################
    # Add at DR 21.1.0

    @requires_resolve_version(added_in="21.1.0")
    def get_settings(self) -> Dict:
        """Returns a dict with all timeline settings.

        Returns the *project* settings instead when the timeline setting
        ``"useCustomSettings"`` is ``"0"``. This is the dict-based replacement for
        the single-key :meth:`get_setting`.

        Returns:
            Dict: all timeline settings

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline.GetSettings()

    @requires_resolve_version(added_in="21.1.0")
    def set_settings(self, settings: Dict) -> bool:
        """Sets the timeline settings with the specified dict of setting names and values.

        This is the dict-based replacement for the single-key :meth:`set_setting`.

        Args:
            settings (Dict): dict of setting names and values

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline.SetSettings(settings)

    @requires_resolve_version(added_in="21.1.0")
    def get_output_blanking(self) -> Dict:
        """Returns the output blanking for the timeline.

        Returns:
            Dict: blanking in pixels, with the keys ``"Top"``, ``"Bottom"``,
                ``"Left"`` and ``"Right"``

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline.GetOutputBlanking()

    @requires_resolve_version(added_in="21.1.0")
    def set_output_blanking(self, output_blanking: "OutputBlanking | dict") -> bool:
        """Sets the output blanking for the timeline.

        Args:
            output_blanking (OutputBlanking | dict): blanking in pixels, with the keys
                ``"Top"``, ``"Bottom"``, ``"Left"`` and ``"Right"``

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        if isinstance(output_blanking, dict):
            blanking_dict = output_blanking
        else:
            blanking_dict = output_blanking.model_dump(exclude_none=True)
        return self._timeline.SetOutputBlanking(blanking_dict)

    @requires_resolve_version(added_in="21.1.0")
    def get_normalize_audio_modes(self) -> List[str]:
        """Returns the list of valid normalization mode names.

        The returned names are the values accepted by the ``normalizationMode``
        option of :meth:`normalize_audio_level`.

        Returns:
            List[str]: valid normalization mode names

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline.GetNormalizeAudioModes()

    @requires_resolve_version(added_in="21.1.0")
    def normalize_audio_level(
        self,
        timeline_items: List[TimelineItem],
        normalize_audio_options: "NormalizeAudioOptions | dict | None" = None,
    ) -> bool:
        """Normalizes the audio level of the specified timeline items.

        Args:
            timeline_items (List[TimelineItem]): timeline items to normalize
            normalize_audio_options (NormalizeAudioOptions | dict, optional):
                normalization options. Defaults to None, which uses DaVinci Resolve's
                defaults ("Sample Peak Program", relative set level mode).

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        items = [timeline_item._timeline_item for timeline_item in timeline_items]
        if normalize_audio_options is None:
            return self._timeline.NormalizeAudioLevel(items)
        if isinstance(normalize_audio_options, dict):
            options_dict = normalize_audio_options
        else:
            options_dict = normalize_audio_options.model_dump(exclude_none=True)
        return self._timeline.NormalizeAudioLevel(items, options_dict)

    @requires_resolve_version(added_in="21.1.0")
    def auto_align_clips(
        self,
        timeline_items: List[TimelineItem],
        auto_align_options: "AutoAlignOptions | dict | None" = None,
    ) -> bool:
        """Aligns the specified timeline items.

        Args:
            timeline_items (List[TimelineItem]): timeline items to align
            auto_align_options (AutoAlignOptions | dict, optional): alignment options.
                Defaults to None, which syncs using timecode.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        items = [timeline_item._timeline_item for timeline_item in timeline_items]
        if auto_align_options is None:
            return self._timeline.AutoAlignClips(items)
        if isinstance(auto_align_options, dict):
            options_dict = auto_align_options
        else:
            options_dict = auto_align_options.model_dump(exclude_none=True)
        return self._timeline.AutoAlignClips(items, options_dict)

    ##############################################################################################################################
    # Add at DR 21.1.2

    @requires_resolve_version(added_in="21.1.2")
    def get_is_enabled(self) -> bool:
        """Returns whether the timeline is enabled.

        Returns:
            bool: True if the timeline is enabled

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._timeline.GetIsEnabled()

    @requires_resolve_version(added_in="21.1.2")
    def set_is_enabled(self, enabled: bool) -> bool:
        """Enables or disables the timeline.

        Note:
            In DaVinci Resolve 21.1.2, after disabling and re-enabling the current
            timeline, editing APIs on it (``TimelineItem.add_effect``,
            ``Timeline.move_items``, ``Timeline.delete_gaps``, ...) keep failing even
            though :meth:`get_is_enabled` returns True again. Calling
            ``Project.set_current_timeline`` with this timeline restores them.

        Args:
            enabled (bool): True to enable, False to disable

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._timeline.SetIsEnabled(enabled)

    @requires_resolve_version(added_in="21.1.2")
    def export_frame(
        self,
        frame_offset: int,
        export_frame_options: "ExportFrameOptions | dict | None" = None,
    ) -> "ExportFrameResult | dict":
        """Exports a frame of the timeline as a still image.

        Args:
            frame_offset (int): 0-based offset from the start of the timeline
            export_frame_options (ExportFrameOptions | dict, optional): output options.
                Returns a base64 encoded JPEG when omitted. Defaults to None.

        Returns:
            ExportFrameResult | dict: the export result, an empty dict if nothing was
                returned. Use ``ExportFrameResult.decode_data()`` for the image bytes.

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.settings import ExportFrameResult

        if export_frame_options is None:
            result = self._timeline.ExportFrame(frame_offset)
        else:
            if not isinstance(export_frame_options, dict):
                export_frame_options = export_frame_options.model_dump(
                    exclude_none=True
                )
            result = self._timeline.ExportFrame(frame_offset, export_frame_options)
        if not result:
            return {}
        return ExportFrameResult(**result)

    @requires_resolve_version(added_in="21.2")
    def export_thumbnails(
        self,
        frames: "List[int | ThumbnailFrame | dict]",
        export_thumbnails_options: "ExportThumbnailsOptions | dict | None" = None,
    ) -> "ExportThumbnailsResult | dict":
        """Renders the given frames into a single composited grid image.

        Each entry in ``frames`` is a 0-based offset from the timeline start. Pass a
        :class:`~pybmd.settings.ThumbnailFrame` instead of a bare ``int`` to set a
        custom cell label.

        Args:
            frames (List[int | ThumbnailFrame | dict]): frames to include in the grid,
                in display order
            export_thumbnails_options (ExportThumbnailsOptions | dict, optional):
                output options. Returns a base64-encoded JPEG sheet when omitted.
                Defaults to None.

        Returns:
            ExportThumbnailsResult | dict: the composited sheet result, an empty dict
                if nothing was returned. Use
                ``ExportThumbnailsResult.decode_data()`` for the image bytes.

        Raises:
            APIVersionError: If Resolve version < 21.2

        Version:
            Added in DaVinci Resolve 21.2
        """
        from pybmd.settings import ExportThumbnailsResult

        resolved_frames = [
            f if isinstance(f, (int, dict)) else f.model_dump(exclude_none=True)
            for f in frames
        ]
        if export_thumbnails_options is None:
            result = self._timeline.ExportThumbnails(resolved_frames)
        else:
            if not isinstance(export_thumbnails_options, dict):
                export_thumbnails_options = export_thumbnails_options.model_dump(
                    exclude_none=True
                )
            result = self._timeline.ExportThumbnails(
                resolved_frames, export_thumbnails_options
            )
        if not result:
            return {}
        return ExportThumbnailsResult(**result)

    @requires_resolve_version(added_in="21.1.2")
    def delete_gaps(self) -> bool:
        """Deletes every gap between clips on the timeline, rippling later content to
        close them.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._timeline.DeleteGaps()

    @requires_resolve_version(added_in="21.1.2")
    def move_items(
        self,
        timeline_items: List[TimelineItem],
        position: "TimelineItemPosition | dict",
        move_linked_items: bool = True,
        subframe_precision: bool = False,
    ) -> bool:
        """Moves timeline items as a group.

        The leftmost item (lowest track on ties) goes to ``position`` and the others keep
        their offsets relative to it. Fails, moving nothing, if any item cannot reach its
        destination.

        Args:
            timeline_items (List[TimelineItem]): items to move
            position (TimelineItemPosition | dict): ``trackIndex`` and/or ``startFrame``
                of the destination; omitted keys keep their current value
            move_linked_items (bool, optional): Move linked items too. Defaults to True.
            subframe_precision (bool, optional): Allow fractional ``startFrame`` values
                for audio clips when the "Align audio edits to frame boundaries"
                preference is off. Defaults to False.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        if not isinstance(position, dict):
            position = position.model_dump(exclude_none=True)
        return self._timeline.MoveItems(
            [timeline_item._timeline_item for timeline_item in timeline_items],
            position,
            move_linked_items,
            subframe_precision,
        )

    ##############################################################################################################################
    # An API in the DR 21.2.1 API reference that pybmd had not wrapped. The changelog does
    # not say which version introduced it, so it carries no version check.

    def get_items_by_unique_ids(
        self, unique_ids: List[str]
    ) -> List[Optional[TimelineItem]]:
        """Returns items from any track matching each unique ID, in the same order.

        Args:
            unique_ids (List[str]): list of item unique IDs from
                :meth:`TimelineItem.get_unique_id`

        Returns:
            List[TimelineItem | None]: matching :class:`TimelineItem` objects in the
                same order as ``unique_ids``, with ``None`` where there is no match
        """
        items = self._timeline.GetItemsByUniqueIds(unique_ids)
        if not items:
            return []
        return [TimelineItem(item) if item is not None else None for item in items]
