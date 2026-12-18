from typing import TYPE_CHECKING, Dict, List, Literal, Optional

from pybmd._wrapper_base import WrapperBase
from pybmd.decorators import requires_resolve_version
from pybmd.gallery_still import GalleryStill
from pybmd.media_pool_item import MediaPoolItem
from pybmd.timeline import OptionalSubTrackType, TrackType
from pybmd.timeline_item import TimelineItem

if TYPE_CHECKING:
    from pybmd.settings import (
        CompoundClipOptions,
        MarkInOut,
        MarkType,
        MarkerColorName,
        MarkerInfo,
        TimelineItemPosition,
    )


def _unwrap_track_type(track_type: TrackType | str) -> str:
    return track_type.value if isinstance(track_type, TrackType) else track_type


class CompoundClip(WrapperBase):
    """The contents of a compound clip: its inner tracks and items.

    Returned by :meth:`~pybmd.timeline_item.TimelineItem.get_compound_clip` and
    :meth:`~pybmd.media_pool_item.MediaPoolItem.get_compound_clip`.

    Note:
        ``CompoundClip`` follows :class:`~pybmd.timeline.Timeline` behaviour.
        Functions that need an open timeline view (:meth:`set_track_enable`,
        :meth:`set_track_lock`, :meth:`delete_track`, :meth:`delete_clips`,
        :meth:`delete_gaps`) require the compound clip to be opened with
        :meth:`open_in_timeline` first. :meth:`grab_still` and
        :meth:`grab_all_stills` open it automatically.

    Version:
        Added in DaVinci Resolve 21.2.2
    """

    def __init__(self, compound_clip):
        super(CompoundClip, self).__init__(compound_clip)
        self._compound_clip = self._object

    def __repr__(self) -> str:
        return f"Compound Clip: {self._compound_clip.GetName()}"

    ##############################################################################################################################
    # Add at DR 21.2.2

    # --- Properties & Identity ---

    @requires_resolve_version(added_in="21.2.2")
    def get_name(self) -> str:
        """Returns the compound clip name.

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetName()

    @requires_resolve_version(added_in="21.2.2")
    def set_name(self, name: str) -> bool:
        """Sets the compound clip's name.

        Args:
            name (str): new compound clip name

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetName(name)

    @requires_resolve_version(added_in="21.2.2")
    def get_unique_id(self) -> str:
        """Returns a unique ID for the compound clip.

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetUniqueId()

    @requires_resolve_version(added_in="21.2.2")
    def get_media_pool_item(self) -> Optional[MediaPoolItem]:
        """Returns the media pool item corresponding to the compound clip.

        Returns:
            MediaPoolItem | None: the corresponding media pool item, or None

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        media_pool_item = self._compound_clip.GetMediaPoolItem()
        if media_pool_item is None:
            return None
        return MediaPoolItem(media_pool_item)

    @requires_resolve_version(added_in="21.2.2")
    def get_start_frame(self) -> int:
        """Returns the frame number at the start of the compound clip.

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetStartFrame()

    @requires_resolve_version(added_in="21.2.2")
    def get_end_frame(self) -> int:
        """Returns the frame number at the end of the compound clip.

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetEndFrame()

    @requires_resolve_version(added_in="21.2.2")
    def get_start_timecode(self) -> str:
        """Returns the start timecode for the compound clip.

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetStartTimecode()

    @requires_resolve_version(added_in="21.2.2")
    def set_start_timecode(self, timecode: str) -> bool:
        """Sets the start timecode of the compound clip.

        Args:
            timecode (str): start timecode string, e.g. ``"01:00:00:00"``

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetStartTimecode(timecode)

    @requires_resolve_version(added_in="21.2.2")
    def get_current_timecode(self) -> str:
        """Returns a string timecode representation for the current playhead position.

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetCurrentTimecode()

    @requires_resolve_version(added_in="21.2.2")
    def set_current_timecode(self, timecode: str) -> bool:
        """Sets the current playhead position from the input timecode.

        Args:
            timecode (str): target timecode string

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetCurrentTimecode(timecode)

    @requires_resolve_version(added_in="21.2.2")
    def get_current_video_item(self) -> Optional[TimelineItem]:
        """Returns the current video timeline item inside the compound clip.

        Note:
            Requires the compound clip to be open as the current timeline
            (:meth:`open_in_timeline`) on an active timeline page (such as Edit or
            Color) with the playhead positioned over a video clip.

        Returns:
            TimelineItem | None: the current video item, or None

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        item = self._compound_clip.GetCurrentVideoItem()
        if item is None:
            return None
        return TimelineItem(item)

    @requires_resolve_version(added_in="21.2.2")
    def get_selected_clips(self) -> List[TimelineItem]:
        """Returns the currently selected timeline items inside the compound clip.

        Returns:
            List[TimelineItem]: currently selected items

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        selected = self._compound_clip.GetSelectedClips()
        if not selected:
            return []
        return [TimelineItem(item) for item in selected]

    @requires_resolve_version(added_in="21.2.2")
    def open_in_timeline(self) -> bool:
        """Opens the compound clip as a timeline in a new tab and makes it the current
        timeline.

        Use :meth:`~pybmd.project.Project.set_current_timeline` to switch back.
        Must be called before using timeline-view-dependent editing methods
        (:meth:`set_track_enable`, :meth:`set_track_lock`, :meth:`delete_track`,
        :meth:`delete_clips`, :meth:`delete_gaps`).

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.OpenInTimeline()

    # --- Mark In / Out ---

    @requires_resolve_version(added_in="21.2.2")
    def get_mark_in_out(self) -> "MarkInOut":
        """Returns the video/audio in/out marks set on the compound clip.

        Returns:
            MarkInOut: model with ``video`` and ``audio`` :class:`~pybmd.settings.MarkInOutRange`
                fields (``None`` when unset; evaluates to ``False`` when neither is set)

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        from pybmd.settings import MarkInOut

        return MarkInOut(**(self._compound_clip.GetMarkInOut() or {}))

    @requires_resolve_version(added_in="21.2.2")
    def set_mark_in_out(
        self,
        mark_in: int,
        mark_out: int,
        mark_type: "MarkType | str" = "all",
    ) -> bool:
        """Sets mark in/out points on the compound clip.

        Args:
            mark_in (int): frame number for in point
            mark_out (int): frame number for out point
            mark_type (MarkType | str, optional): ``"video"``, ``"audio"``, or
                ``"all"``. Defaults to ``"all"``.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetMarkInOut(mark_in, mark_out, mark_type)

    @requires_resolve_version(added_in="21.2.2")
    def clear_mark_in_out(self, mark_type: "MarkType | str" = "all") -> bool:
        """Clears mark in/out points from the compound clip.

        Args:
            mark_type (MarkType | str, optional): ``"video"``, ``"audio"``, or
                ``"all"``. Defaults to ``"all"``.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.ClearMarkInOut(mark_type)

    # --- Stills ---

    @requires_resolve_version(added_in="21.2.2")
    def grab_still(self) -> Optional[GalleryStill]:
        """Grabs a still from the current video clip.

        Automatically opens the compound clip in a timeline view if needed.

        Returns:
            GalleryStill | None: grabbed still, or None if unavailable

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        still = self._compound_clip.GrabStill()
        if still is None:
            return None
        return GalleryStill(still)

    @requires_resolve_version(added_in="21.2.2")
    def grab_all_stills(self, still_frame_source: int) -> List[GalleryStill]:
        """Grabs stills from all clips in the compound clip.

        Automatically opens the compound clip in a timeline view if needed.

        Args:
            still_frame_source (int): ``1`` = First frame, ``2`` = Middle frame

        Returns:
            List[GalleryStill]: list of grabbed stills

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        stills = self._compound_clip.GrabAllStills(still_frame_source)
        if not stills:
            return []
        return [GalleryStill(still) for still in stills]

    # --- Markers ---

    @requires_resolve_version(added_in="21.2.2")
    def add_marker(
        self,
        frame_id: int,
        color: "MarkerColorName | str",
        name: str,
        note: str,
        duration: int,
        custom_data: Optional[str] = None,
    ) -> bool:
        """Creates a new marker at the given frame offset.

        Args:
            frame_id (int): frame position of the marker
            color (MarkerColorName | str): marker color name, e.g. ``"Blue"``, ``"Green"``
            name (str): marker name
            note (str): marker note
            duration (int): marker duration in frames
            custom_data (str, optional): optional custom data string attached to the
                marker. Defaults to None.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        if custom_data is None:
            return self._compound_clip.AddMarker(frame_id, color, name, note, duration)
        return self._compound_clip.AddMarker(
            frame_id, color, name, note, duration, custom_data
        )

    @requires_resolve_version(added_in="21.2.2")
    def delete_markers_by_color(
        self, color: "MarkerColorName | Literal['All'] | str"
    ) -> bool:
        """Deletes all markers of the specified color.

        Pass ``"All"`` to delete all markers.

        Args:
            color (MarkerColorName | Literal['All'] | str): color name or ``"All"``

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteMarkersByColor(color)

    @requires_resolve_version(added_in="21.2.2")
    def delete_marker_by_color(
        self, color: "MarkerColorName | Literal['All'] | str"
    ) -> bool:
        """Alias for :meth:`delete_markers_by_color` for parity with
        :meth:`~pybmd.timeline.Timeline.delete_marker_by_color`.

        Args:
            color (MarkerColorName | Literal['All'] | str): color name or ``"All"``

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteMarkersByColor(color)

    @requires_resolve_version(added_in="21.2.2")
    def delete_marker_at_frame(self, frame_num: int) -> bool:
        """Deletes the marker at the given frame number.

        Args:
            frame_num (int): frame number of the marker

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteMarkerAtFrame(frame_num)

    @requires_resolve_version(added_in="21.2.2")
    def delete_marker_by_custom_data(self, custom_data: str) -> bool:
        """Deletes the first matching marker with the specified custom data.

        Args:
            custom_data (str): custom data to match

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteMarkerByCustomData(custom_data)

    @requires_resolve_version(added_in="21.2.2")
    def get_markers(self) -> Dict[int, "MarkerInfo"]:
        """Returns all markers on the compound clip keyed by integer frame offset.

        Returns:
            Dict[int, MarkerInfo]: mapping of ``frame_id -> MarkerInfo``

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        from pybmd.settings import MarkerInfo

        markers = self._compound_clip.GetMarkers() or {}
        return {int(frame_id): MarkerInfo(**info) for frame_id, info in markers.items()}

    @requires_resolve_version(added_in="21.2.2")
    def get_marker_by_custom_data(self, custom_data: str) -> Optional["MarkerInfo"]:
        """Returns marker info for the first marker matching ``custom_data``.

        Args:
            custom_data (str): custom data string to search for

        Returns:
            MarkerInfo | None: matching marker info, or None if not found

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        from pybmd.settings import MarkerInfo

        info = self._compound_clip.GetMarkerByCustomData(custom_data)
        if not info:
            return None
        return MarkerInfo(**info)

    @requires_resolve_version(added_in="21.2.2")
    def update_marker_custom_data(self, frame_id: int, custom_data: str) -> bool:
        """Updates custom data for the marker at the given frame offset.

        Args:
            frame_id (int): marker frame offset
            custom_data (str): new custom data string

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.UpdateMarkerCustomData(frame_id, custom_data)

    @requires_resolve_version(added_in="21.2.2")
    def get_marker_custom_data(self, frame_id: int) -> str:
        """Returns the custom data string for the marker at the given frame offset.

        Args:
            frame_id (int): marker frame offset

        Returns:
            str: custom data string

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetMarkerCustomData(frame_id)

    # --- Tracks & Items ---

    @requires_resolve_version(added_in="21.2.2")
    def get_track_count(self, track_type: TrackType | str) -> int:
        """Returns the number of tracks for the given track type.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``

        Returns:
            int: track count

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetTrackCount(_unwrap_track_type(track_type))

    @requires_resolve_version(added_in="21.2.2")
    def get_item_list_in_track(
        self, track_type: TrackType | str, index: int
    ) -> List[TimelineItem]:
        """Returns the list of timeline items on the specified track.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            index (int): 1-based track index

        Returns:
            List[TimelineItem]: items on the track

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        items = self._compound_clip.GetItemListInTrack(
            _unwrap_track_type(track_type), index
        )
        if not items:
            return []
        return [TimelineItem(item) for item in items]

    @requires_resolve_version(added_in="21.2.2")
    def get_items_by_unique_ids(
        self, unique_ids: List[str]
    ) -> List[Optional[TimelineItem]]:
        """Returns items from any track matching each unique ID, in input order.

        Args:
            unique_ids (List[str]): list of item unique IDs from
                :meth:`~pybmd.timeline_item.TimelineItem.get_unique_id`

        Returns:
            List[TimelineItem | None]: matching items in order, with ``None``
                where there is no match

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        items = self._compound_clip.GetItemsByUniqueIds(unique_ids)
        if not items:
            return []
        return [TimelineItem(item) if item is not None else None for item in items]

    @requires_resolve_version(added_in="21.2.2")
    def get_is_track_enabled(
        self, track_type: TrackType | str, track_index: int
    ) -> bool:
        """Returns True if the specified track is enabled.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index

        Returns:
            bool: True if enabled, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetIsTrackEnabled(
            _unwrap_track_type(track_type), track_index
        )

    @requires_resolve_version(added_in="21.2.2")
    def set_track_enable(
        self, track_type: TrackType | str, track_index: int, enabled: bool
    ) -> bool:
        """Enables or disables the specified track.

        Note:
            Requires the compound clip to be opened with :meth:`open_in_timeline` first.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index
            enabled (bool): True to enable, False to disable

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetTrackEnable(
            _unwrap_track_type(track_type), track_index, enabled
        )

    @requires_resolve_version(added_in="21.2.2")
    def get_track_name(self, track_type: TrackType | str, track_index: int) -> str:
        """Returns the track name for the specified track.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index

        Returns:
            str: track name

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetTrackName(
            _unwrap_track_type(track_type), track_index
        )

    @requires_resolve_version(added_in="21.2.2")
    def set_track_name(
        self, track_type: TrackType | str, track_index: int, name: str
    ) -> bool:
        """Sets the track name for the specified track.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index
            name (str): new track name

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetTrackName(
            _unwrap_track_type(track_type), track_index, name
        )

    @requires_resolve_version(added_in="21.2.2")
    def get_track_sub_type(self, track_type: TrackType | str, track_index: int) -> str:
        """Returns an audio track's format subtype (e.g. ``"mono"``, ``"stereo"``,
        ``"5.1"``, ``"adaptive1"``).

        Args:
            track_type (TrackType | str): track type (typically ``TrackType.AUDIO_TRACK``
                or ``"audio"``)
            track_index (int): 1-based track index

        Returns:
            str: track format subtype

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetTrackSubType(
            _unwrap_track_type(track_type), track_index
        )

    @requires_resolve_version(added_in="21.2.2")
    def get_is_track_locked(
        self, track_type: TrackType | str, track_index: int
    ) -> bool:
        """Returns True if the specified track is locked.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index

        Returns:
            bool: True if locked, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.GetIsTrackLocked(
            _unwrap_track_type(track_type), track_index
        )

    @requires_resolve_version(added_in="21.2.2")
    def set_track_lock(
        self, track_type: TrackType | str, track_index: int, locked: bool
    ) -> bool:
        """Locks or unlocks the specified track.

        Note:
            Requires the compound clip to be opened with :meth:`open_in_timeline` first.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index
            locked (bool): True to lock, False to unlock

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetTrackLock(
            _unwrap_track_type(track_type), track_index, locked
        )

    @requires_resolve_version(added_in="21.2.2")
    def add_track(
        self,
        track_type: TrackType | str,
        sub_track_type: OptionalSubTrackType | Dict | str | None = None,
    ) -> bool:
        """Adds a track of the given type to the compound clip.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            sub_track_type (OptionalSubTrackType | dict | str, optional): optional
                sub-track type (required for ``"audio"`` tracks, e.g.
                ``OptionalSubTrackType.STEREO``, ``"stereo"``, or
                ``{"audioType": "stereo", "index": 1}``). Defaults to None.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        resolved_type = _unwrap_track_type(track_type)
        if sub_track_type is None:
            return self._compound_clip.AddTrack(resolved_type)
        if isinstance(sub_track_type, OptionalSubTrackType):
            return self._compound_clip.AddTrack(resolved_type, sub_track_type.value)
        return self._compound_clip.AddTrack(resolved_type, sub_track_type)

    @requires_resolve_version(added_in="21.2.2")
    def delete_track(self, track_type: TrackType | str, track_index: int) -> bool:
        """Deletes the specified track from the compound clip.

        Note:
            Requires the compound clip to be opened with :meth:`open_in_timeline` first.

        Args:
            track_type (TrackType | str): ``"video"``, ``"audio"``, or ``"subtitle"``
            track_index (int): 1-based track index (``1 <= track_index <= get_track_count(track_type)``)

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteTrack(
            _unwrap_track_type(track_type), track_index
        )

    # --- Editing & Nesting ---

    @requires_resolve_version(added_in="21.2.2")
    def delete_clips(
        self, timeline_items: List[TimelineItem], ripple_delete: bool = False
    ) -> bool:
        """Deletes specified timeline items from the compound clip.

        Note:
            Requires the compound clip to be opened with :meth:`open_in_timeline` first.

        Args:
            timeline_items (List[TimelineItem]): items to delete
            ripple_delete (bool, optional): perform ripple delete if True.
                Defaults to False.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteClips(
            [item._timeline_item for item in timeline_items],
            ripple_delete,
        )

    @requires_resolve_version(added_in="21.2.2")
    def delete_gaps(self) -> bool:
        """Deletes all gaps between clips in the compound clip, rippling content to
        close the gaps.

        Note:
            Requires the compound clip to be opened with :meth:`open_in_timeline` first.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.DeleteGaps()

    @requires_resolve_version(added_in="21.2.2")
    def set_clips_linked(
        self, timeline_items: List[TimelineItem], linked: bool
    ) -> bool:
        """Links or unlinks the specified timeline items.

        Args:
            timeline_items (List[TimelineItem]): items to link or unlink
            linked (bool): True to link, False to unlink

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        return self._compound_clip.SetClipsLinked(
            [item._timeline_item for item in timeline_items],
            linked,
        )

    @requires_resolve_version(added_in="21.2.2")
    def move_items(
        self,
        timeline_items: List[TimelineItem],
        position: "TimelineItemPosition | dict",
        move_linked_items: bool = True,
        subframe_precision: bool = False,
    ) -> bool:
        """Moves timeline items as a group inside the compound clip.

        The leftmost item (lowest track on ties) moves to ``position`` and the other
        items move relative to it. Fails without moving anything if any item cannot
        reach its destination.

        Args:
            timeline_items (List[TimelineItem]): items to move
            position (TimelineItemPosition | dict): ``trackIndex`` and/or ``startFrame``
                of the destination; omitted keys keep their current value
            move_linked_items (bool, optional): move linked items too. Defaults to True.
            subframe_precision (bool, optional): allow fractional ``startFrame`` values
                for audio clips when the "Align audio edits to frame boundaries"
                preference is off. Defaults to False.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        if not isinstance(position, dict):
            position = position.model_dump(exclude_none=True)
        return self._compound_clip.MoveItems(
            [item._timeline_item for item in timeline_items],
            position,
            move_linked_items,
            subframe_precision,
        )

    @requires_resolve_version(added_in="21.2.2")
    def create_compound_clip(
        self,
        timeline_items: List[TimelineItem],
        clip_info: "CompoundClipOptions | dict | None" = None,
    ) -> Optional[TimelineItem]:
        """Creates a nested compound clip from the specified inner timeline items.

        Args:
            timeline_items (List[TimelineItem]): items to group into a compound clip
            clip_info (CompoundClipOptions | dict, optional): optional compound clip
                options (``startTimecode`` and/or ``name``). Defaults to None.

        Returns:
            TimelineItem | None: created compound clip timeline item, or None on failure

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        raw_items = [item._timeline_item for item in timeline_items]
        if clip_info is None:
            result = self._compound_clip.CreateCompoundClip(raw_items)
        else:
            if not isinstance(clip_info, dict):
                clip_info = clip_info.model_dump(exclude_none=True)
            result = self._compound_clip.CreateCompoundClip(raw_items, clip_info)
        if result is None:
            return None
        return TimelineItem(result)

    @requires_resolve_version(added_in="21.2.2")
    def create_fusion_clip(
        self, timeline_items: List[TimelineItem]
    ) -> Optional[TimelineItem]:
        """Creates a nested Fusion clip from the specified inner timeline items.

        Args:
            timeline_items (List[TimelineItem]): items to combine into a Fusion clip

        Returns:
            TimelineItem | None: created Fusion clip timeline item, or None on failure

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        result = self._compound_clip.CreateFusionClip(
            [item._timeline_item for item in timeline_items]
        )
        if result is None:
            return None
        return TimelineItem(result)
