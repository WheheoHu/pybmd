from enum import Enum
from typing import TYPE_CHECKING, Any, Dict, List, Optional
from multimethod import multimethod

from pybmd._wrapper_base import WrapperBase
from pybmd.decorators import (
    minimum_resolve_version,
    require_resolve_version_for_argument,
    requires_resolve_version,
    warn_deprecated_calling_convention,
)

if TYPE_CHECKING:
    from pybmd.compound_clip import CompoundClip
    from pybmd.folder import Folder
    from pybmd.photo_album import PhotoAlbum
    from pybmd.settings import (
        ClipPropertyOptions,
        ExportFrameOptions,
        ExportFrameResult,
        ExportThumbnailsOptions,
        ExportThumbnailsResult,
        MarkInOut,
        MarkType,
        MarkerColor,
        MarkerColorName,
        MarkerInfo,
        MotionDeblurSettings,
        ThumbnailFrame,
        Transcription,
    )
    from pybmd.timeline import Timeline


class MediaPoolItem(WrapperBase):
    """docstring for MediaPoolItem."""

    def __init__(self, media_pool_item):
        super(MediaPoolItem, self).__init__(media_pool_item)
        self._media_pool_item = self._object

    def __repr__(self) -> str:
        return f"Media Pool Item: {self.get_name()}"

    def add_flag(self, color: str) -> bool:
        """Add a flag to the clip."""
        return self._media_pool_item.AddFlag(color)

    def clear_flags(self, color: str = "All") -> bool:
        """Clears the flags of the given color. "All" clears every flag.

        Args:
            color (str, optional): flag color, e.g. "Blue", or "All". Defaults to "All".

        Returns:
            bool: True if successful, False otherwise
        """
        return self._media_pool_item.ClearFlags(color)

    def add_marker(
        self,
        frame_id: int,
        color: "MarkerColorName | str",
        name: str,
        note: str,
        duration: int,
        custom_data: Optional[str] = None,
    ) -> bool:
        """Add a marker to the clip.

        Args:
            frame_id (int): position of the marker
            color (MarkerColorName | str): color of the marker
            name (str): name of the marker
            note (str): marker note
            duration (int): marker duration
            custom_data (str, optional): optional data attached to the marker.
                Defaults to None.

        Returns:
            bool: true if success, false if fail
        """
        if custom_data is None:
            return self._media_pool_item.AddMarker(
                frame_id, color, name, note, duration
            )
        return self._media_pool_item.AddMarker(
            frame_id, color, name, note, duration, custom_data
        )

    def clear_clip_color(self) -> bool:
        """clear clip color.

        :return: bool
        """
        return self._media_pool_item.ClearClipColor()

    def clear_flag_color(self, color: str) -> bool:
        """Clears the flag of the given color if one exists. An "All" argument is supported and clears all flags.

        Same as :meth:`clear_flags`, kept for backward compatibility.

        :param color: color of the flag to clear
        :type color: str
        :return: true if success, false if fail
        :rtype: bool
        """
        # DaVinci Resolve has no ClearFlagColor; this used to raise
        # "'NoneType' object is not callable". ClearFlags is the actual API.
        return self._media_pool_item.ClearFlags(color)

    def delete_marker_at_frame(self, frame_num: int) -> bool:
        """Delete marker at frame number from the media pool item.

        :param frame_num: frame number of the marker to delete
        :type frame_num: int
        :return: true if success, false if fail
        :rtype: bool
        """
        return self._media_pool_item.DeleteMarkerAtFrame(frame_num)

    def delete_marker_by_custom_data(self, custom_data: str) -> bool:
        """Delete first matching marker with specified customData.

        Args:
            custom_data (str): custom data

        Returns:
            bool: true if success, false if fail
        """
        return self._media_pool_item.DeleteMarkerByCustomData(custom_data)

    def delete_marker_by_color(self, color: str) -> bool:
        """delete all markers with the given color.

        Args:
            color (str): color of the marker to delete. An "All" argument deletes all color markers.

        Returns:
            bool: true if success, false if fail
        """
        return self._media_pool_item.DeleteMarkersByColor(color)

    def delete_markers_by_color(self, color: str) -> bool:
        """Delete all markers with the given color.

        Alias for :meth:`delete_marker_by_color` matching Resolve's
        ``DeleteMarkersByColor`` name. ``"All"`` deletes all markers.
        """
        return self._media_pool_item.DeleteMarkersByColor(color)

    def get_clip_color(self) -> str:
        """get clip color.

        Returns:
            str: color name
        """
        return self._media_pool_item.GetClipColor()

    # TODO property_name as data class
    def get_clip_property(
        self,
        property_name: str | None = None,
        options: "ClipPropertyOptions | dict | None" = None,
    ) -> str | dict:
        """Returns clip property value(s).

        Args:
            property_name (str, optional): clip property key. Defaults to None.
            options (ClipPropertyOptions | dict, optional): clip property query
                options (e.g. ``ClipPropertyOptions(skipEmpty=True)`` to omit
                properties with empty values). Needs DR 21.2.1+; only sent when
                provided. Defaults to None.

        Returns:
            str | dict: property value; if no property name is specified, a dict of
                clip properties is returned.

        Raises:
            APIVersionError: If ``options`` is provided on Resolve < 21.2.1

        Deprecated:
            Passing 'property_name' is a deprecated calling convention since DaVinci
            Resolve 21.1.0. Call without 'property_name' and index into the returned dict.
        """
        if property_name is not None:
            warn_deprecated_calling_convention(
                "MediaPoolItem.get_clip_property(property_name)",
                deprecated_in="21.1.0",
                moved_to="get_clip_property() and index into the returned dict",
            )
        if options is not None:
            require_resolve_version_for_argument(
                "MediaPoolItem.get_clip_property", "options", "21.2.1"
            )
            if not isinstance(options, dict):
                options = options.model_dump(exclude_none=True)
            return self._media_pool_item.GetClipProperty(property_name, options)
        return self._media_pool_item.GetClipProperty(property_name)

    def get_flag_list(self) -> list:
        """get flag list.

        Returns:
            list: flag colors assigned to the item.
        """
        return self._media_pool_item.GetFlagList()

    def get_marker_by_custom_data(self, custom_data: str) -> Optional["MarkerInfo"]:
        """Return marker information of first marker matching the custom data.

        Args:
            custom_data (str): specific custom data

        Returns:
            MarkerInfo | None: marker info, or None if not found
        """
        from pybmd.settings import MarkerInfo

        info = self._media_pool_item.GetMarkerByCustomData(custom_data)
        if not info:
            return None
        return MarkerInfo(**info)

    def get_marker_custom_data(self, freamid: int) -> str:
        """return marker custom data.

        Args:
            freamid (int): frame id of the marker

        Returns:
            str: custom data of the marker
        """
        return self._media_pool_item.GetMarkerCustomData(freamid)

    def get_markers(self) -> Dict[int, "MarkerInfo"]:
        """Return a dict of all markers keyed by integer frame offset.

        Returns:
            Dict[int, MarkerInfo]: mapping of frame position to :class:`~pybmd.settings.MarkerInfo`
        """
        from pybmd.settings import MarkerInfo

        markers = self._media_pool_item.GetMarkers() or {}
        return {int(frame_id): MarkerInfo(**info) for frame_id, info in markers.items()}

    def get_media_id(self) -> str:
        """return media id for the clip."""
        return self._media_pool_item.GetMediaId()

    # TODO metadata_type as data class
    def get_metadata(self, metadata_type: str | None = None) -> str | dict:
        """return metadata value of the key metadata_type.

        Args:
            metadata_type (str, optional): metadata type. Defaults to None.

        Returns:
            str | dict: metadata value; if no argument is specified, a dict of all set metadata properties is returned.

        Deprecated:
            Passing 'metadata_type' is a deprecated calling convention since DaVinci
            Resolve 21.1.0. Call without arguments and index into the returned dict.
        """
        if metadata_type is not None:
            warn_deprecated_calling_convention(
                "MediaPoolItem.get_metadata(metadata_type)",
                deprecated_in="21.1.0",
                moved_to="get_metadata() and index into the returned dict",
            )
        return self._media_pool_item.GetMetadata(metadata_type)

    def get_name(self) -> str:
        """return name of the clip."""
        return self._media_pool_item.GetName()

    @requires_resolve_version(added_in="20.2.0")
    def set_name(self, name: str) -> bool:
        """Sets the clip's name to the specified string.

        Args:
            name (str): The new name for the clip

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 20.2.0

        Version:
            Added in DaVinci Resolve 20.2.0
        """
        return self._media_pool_item.SetName(name)

    def link_proxy_media(self, proxy_media_file_path: str) -> bool:
        """Links proxy media located at path specified by arg 'proxyMediaFilePath' with the current clip.

        Args:
            proxy_media_file_path (str): should be absolute clip path.

        Returns:
            bool: true if success, false if fail
        """
        return self._media_pool_item.LinkProxyMedia(str(proxy_media_file_path))

    def replace_clip(self, file_path: str) -> bool:
        """Replaces the underlying asset and metadata of MediaPoolItem with the specified absolute clip path."""
        return self._media_pool_item.ReplaceClip(str(file_path))

    def set_clip_color(self, color_name: str) -> bool:
        """set clip color with the given color name.

        Args:
            color_name (str): color name

        Returns:
            bool: true if success, false if fail
        """
        return self._media_pool_item.SetClipColor(color_name)

    def set_clip_property(self, property_type: str, property_value: Any) -> bool:
        """Set clip property with the given property type and value.

        Note:
            Since DaVinci Resolve 21.2.2, setting ``"FPS"`` applies custom frame rate
            values (e.g. ``"400"`` or ``400``).

        Args:
            property_type (str): property type
            property_value (Any): property value

        Returns:
            bool: true if success, false if fail
        """
        return self._media_pool_item.SetClipProperty(property_type, property_value)

    # TODO metadata_type as data class
    def set_metadata(
        self, metadata_type: str | dict, metadata_value: str | None = None
    ) -> bool:
        """set metadata with the given metadata dict, or metadata type and value.

        Args:
            metadata_type (str | dict): metadata dict, e.g. ``{"Scene": "42"}``, or a
                single metadata type
            metadata_value (str, optional): metadata value, only used when a single
                metadata type is given. Defaults to None.

        Returns:
            bool: true if success, false if fail

        Deprecated:
            The ``(metadata_type, metadata_value)`` calling convention is deprecated
            since DaVinci Resolve 21.1.0, pass a dict instead - for single keys
            ``set_metadata({"Scene": "42"})``.
        """
        if isinstance(metadata_type, dict):
            return self._media_pool_item.SetMetadata(metadata_type)

        warn_deprecated_calling_convention(
            "MediaPoolItem.set_metadata(metadata_type, metadata_value)",
            deprecated_in="21.1.0",
            moved_to="set_metadata({metadata_type: metadata_value})",
        )
        return self._media_pool_item.SetMetadata(metadata_type, metadata_value)

    def unlink_proxy_media(self) -> bool:
        """Unlinks proxy media from the current clip."""
        return self._media_pool_item.UnlinkProxyMedia()

    def update_marker_custom_data(self, frame_id: int, custom_data: str) -> bool:
        """update marker custom data.

        Args:
            frame_id (int): maker frame id
            custom_data (str): maker custom data

        Returns:
            bool: true if success, false if fail
        """
        return self._media_pool_item.UpdateMarkerCustomData(frame_id, custom_data)

    def updata_marker_custom_data(self, frame_id: int, custom_data: str) -> bool:
        """Deprecated: use :meth:`update_marker_custom_data` instead (kept for backward compatibility)."""
        return self.update_marker_custom_data(frame_id, custom_data)

    ###############################################################################
    # Add at DR18.0.0

    @minimum_resolve_version("18.0.0")
    def get_unique_id(self) -> str:
        """return unique id of the clip."""
        return self._media_pool_item.GetUniqueId()

    ##############################################################################################################################
    # Add at DR18.5.0

    @minimum_resolve_version("18.5.0")
    def transcribe_audio(
        self,
        use_speaker_detection: bool | None = None,
        transcribe_as_nested_clip: bool = False,
    ) -> bool:
        """Transcribes audio of the MediaPoolItem.

        Since DaVinci Resolve 21.1.1 transcription is non-blocking: this returns once
        the job has started. Poll ``Project.get_transcribe_audio_status`` for progress.

        Args:
            use_speaker_detection (bool, optional): Whether to use speaker detection
                when transcribing. If None, the project's setting is used. Defaults to None.
            transcribe_as_nested_clip (bool, optional): For a timeline item, transcribes
                it as a nested clip (read back with
                ``get_transcription(use_nested_clip_transcription=True)``). Only sent when
                True; part of the DR 21.1.2 API reference. Defaults to False.

        Returns:
            bool: Returns True if successful; False otherwise
        """
        if transcribe_as_nested_clip:
            return self._media_pool_item.TranscribeAudio(use_speaker_detection, True)
        if use_speaker_detection is None:
            return self._media_pool_item.TranscribeAudio()
        return self._media_pool_item.TranscribeAudio(use_speaker_detection)

    @minimum_resolve_version("18.5.0")
    def clear_transcription(
        self, clear_nested_clip_transcription: bool = False
    ) -> bool:
        """Clears audio transcription of the MediaPoolItem.

        Args:
            clear_nested_clip_transcription (bool, optional): For a timeline item,
                clears its nested-clip transcription instead. Only sent when True.
                Defaults to False.

        Returns:
            bool: Returns True if successful; False otherwise.
        """
        if clear_nested_clip_transcription:
            return self._media_pool_item.ClearTranscription(True)
        return self._media_pool_item.ClearTranscription()

    ##############################################################################################################################
    # Add at DR 19.0.0

    @requires_resolve_version(added_in="19.0.0")
    def get_audio_mapping(self) -> str:
        """Returns a string with MediaPoolItem's audio mapping information. Check 'Audio Mapping' section for more information.

        Returns:
            str: json formatted string

        Raises:
            APIVersionError: If Resolve version < 19.0.0

        Version:
            Added in DaVinci Resolve 19.0.0
        """
        return self._media_pool_item.GetAudioMapping()

    ##############################################################################################################################
    # Add at DR 19.0.2

    @requires_resolve_version(added_in="19.0.2")
    def get_third_party_metadata(self, metadata_type: str | None = None) -> str | dict:
        """Returns the third party metadata value for the key 'metadataType'.

        Args:
            metadata_type (str, optional): If no argument is specified, a dict of all set third parth metadata properties is returned. Defaults to None.

        Returns:
            str | dict: third party metadata value

        Raises:
            APIVersionError: If Resolve version < 19.0.2

        Version:
            Added in DaVinci Resolve 19.0.2
        """
        return self._media_pool_item.GetThirdPartyMetadata(metadata_type)

    @multimethod
    @requires_resolve_version(
        added_in="19.0.2",
        deprecated_in="21.1.0",
        moved_to="set_third_party_metadata({metadata_type: metadata_value})",
        notes="Deprecated calling convention since DR 21.1.0. Pass a dict instead",
    )
    def set_third_party_metadata(self, metadata_type: str, metadata_value: str) -> bool:
        """Sets/Add the given third party metadata to metadata_value (string).

        Args:
            metadata_type (str): metadata type
            metadata_value (str): metadata value

        Returns:
            bool: Returns True if successful.

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, pass a dict
            instead - for single keys
            ``set_third_party_metadata({metadata_type: metadata_value})``.
        """
        return self._media_pool_item.SetThirdPartyMetadata(
            metadata_type, metadata_value
        )

    @multimethod
    @requires_resolve_version(added_in="19.0.2")
    def set_third_party_metadata(self, metadata_dict: dict) -> bool:  # noqa: F811
        """Sets/Add the given third party metadata to metadata_value (string).

        Args:
            metadata_dict (dict): metadata dict

        Returns:
            bool: Returns True if successful.
        """
        return self._media_pool_item.SetThirdPartyMetadata(metadata_dict)

    ##############################################################################################################################
    # Add at DR 19.1.0

    @requires_resolve_version(added_in="19.1.0")
    def get_mark_in_out(self) -> "MarkInOut":
        """Returns the video/audio in/out marks set on the media pool item.

        Returns:
            MarkInOut: model with ``video`` and ``audio`` :class:`~pybmd.settings.MarkInOutRange`
                fields (``None`` when unset; evaluates to ``False`` when neither is set)

        Raises:
            APIVersionError: If Resolve version < 19.1.0

        Version:
            Added in DaVinci Resolve 19.1.0
        """
        from pybmd.settings import MarkInOut

        return MarkInOut(**(self._media_pool_item.GetMarkInOut() or {}))

    @requires_resolve_version(added_in="19.1.0")
    def set_mark_in_out(
        self, mark_in: int, mark_out: int, type: "MarkType | str" = "all"
    ) -> bool:
        """Sets mark in/out of type "video", "audio" or "all" (default).

        Args:
            mark_in (int): mark in
            mark_out (int): mark out
            type (MarkType | str, optional): Defaults to "all".

        Returns:
            bool: Returns True if successful.
        """
        return self._media_pool_item.SetMarkInOut(mark_in, mark_out, type)

    @requires_resolve_version(added_in="19.1.0")
    def clear_mark_in_out(self, type: "MarkType | str" = "all") -> bool:
        """Clears mark in/out of type "video", "audio" or "all" (default).

        Args:
            type (MarkType | str, optional): Defaults to 'all'.

        Returns:
            bool: Returns True if successful.
        """
        return self._media_pool_item.ClearMarkInOut(type)

    ##############################################################################################################################
    # Add at DR 20.0.0

    @requires_resolve_version(added_in="20.0.0")
    def link_full_resolution_media(self, full_res_media_path: str) -> bool:
        """Links proxy media to full resolution media files specified via its path.

        Args:
            full_res_media_path (str): path to full resolution media file

        Returns:
            bool: Returns True if successful.

        Raises:
            APIVersionError: If Resolve version < 20.0.0

        Version:
            Added in DaVinci Resolve 20.0.0
        """
        return self._media_pool_item.LinkFullResolutionMedia(full_res_media_path)

    @requires_resolve_version(added_in="20.0.0")
    def replace_clip_preserve_sub_clip(self, file_path: str) -> bool:
        """Replaces the underlying asset and metadata of a video or audio clip with the specified absolute clip path, preserving original sub clip extents.

        Args:
            file_path (str): absolute path to replacement clip

        Returns:
            bool: Returns True if successful.

        Raises:
            APIVersionError: If Resolve version < 20.0.0

        Version:
            Added in DaVinci Resolve 20.0.0
        """
        return self._media_pool_item.ReplaceClipPreserveSubClip(file_path)

    @requires_resolve_version(added_in="20.0.0")
    def monitor_growing_file(self) -> bool:
        """Monitor a file as long as it keeps growing (stops if the file does not grow for some time).

        Returns:
            bool: Returns True if successful.

        Raises:
            APIVersionError: If Resolve version < 20.0.0

        Version:
            Added in DaVinci Resolve 20.0.0
        """
        return self._media_pool_item.MonitorGrowingFile()

    ##############################################################################################################################
    # Add at DR 21.0.2

    @requires_resolve_version(added_in="21.0.2")
    def perform_audio_classification(self) -> bool:
        """Analyzes and classifies the audio of the MediaPoolItem into categories and subcategories.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites; returns False if requirements are not met.

        Returns:
            bool: Returns True if successful, False otherwise.

        Raises:
            APIVersionError: If Resolve version < 21.0.2

        Version:
            Added in DaVinci Resolve 21.0.2
        """
        return self._media_pool_item.PerformAudioClassification()

    @requires_resolve_version(added_in="21.0.2")
    def clear_audio_classification(self) -> bool:
        """Clears audio classification of the MediaPoolItem.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites; returns False if requirements are not met.

        Returns:
            bool: Returns True if successful, False otherwise.

        Raises:
            APIVersionError: If Resolve version < 21.0.2

        Version:
            Added in DaVinci Resolve 21.0.2
        """
        return self._media_pool_item.ClearAudioClassification()

    @requires_resolve_version(added_in="21.0.2")
    def remove_motion_blur(
        self, deblur_option: "MotionDeblurSettings | dict"
    ) -> "MediaPoolItem":
        """Applies motion deblur on the MediaPoolItem.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites.

        Args:
            deblur_option (MotionDeblurSettings | dict): Motion deblur settings.
                A ``MotionDeblurSettings`` model or a raw dict.

        Returns:
            MediaPoolItem: The newly created MediaPoolItem.

        Raises:
            APIVersionError: If Resolve version < 21.0.2

        Version:
            Added in DaVinci Resolve 21.0.2
        """
        if isinstance(deblur_option, dict):
            option_dict = deblur_option
        else:
            option_dict = deblur_option.model_dump(exclude_none=True)
        return MediaPoolItem(self._media_pool_item.RemoveMotionBlur(option_dict))

    @requires_resolve_version(added_in="21.0.2")
    def analyze_for_intellisearch(
        self, identify_faces: bool, is_better_mode: bool
    ) -> bool:
        """Performs Intellisearch analysis on the MediaPoolItem.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites (AI IntelliSearch Faster/Better Extras); returns False if
        requirements are not met.

        Args:
            identify_faces (bool): Whether to identify faces.
            is_better_mode (bool): Whether to use Better mode (else Faster mode).

        Returns:
            bool: Returns True if required packages are installed and analysis is successful.

        Raises:
            APIVersionError: If Resolve version < 21.0.2

        Version:
            Added in DaVinci Resolve 21.0.2
        """
        return self._media_pool_item.AnalyzeForIntellisearch(
            identify_faces, is_better_mode
        )

    @requires_resolve_version(added_in="21.0.2")
    def analyze_for_slate(self, marker_color: "MarkerColor | str") -> bool:
        """Performs Slate analysis on the MediaPoolItem using the current settings and specified marker color.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites (AI Slate ID Extras); returns False if requirements are not met.
        Since DaVinci Resolve 21.1.1 the analysis is non-blocking: poll
        ``Project.get_analyze_for_slate_status`` for progress.

        Args:
            marker_color (MarkerColor | str): Marker color to use. A ``MarkerColor``
                enum member or the underlying color string.

        Returns:
            bool: Returns True if required packages are installed and analysis is successful.

        Raises:
            APIVersionError: If Resolve version < 21.0.2

        Version:
            Added in DaVinci Resolve 21.0.2
        """
        color = marker_color.value if isinstance(marker_color, Enum) else marker_color
        return self._media_pool_item.AnalyzeForSlate(color)

    ##############################################################################################################################
    # Add at DR 21.0.4

    @requires_resolve_version(added_in="21.0.4")
    def get_timeline(self) -> "Timeline | None":
        """Returns the Timeline object if the MediaPoolItem is a timeline clip.

        Returns:
            Timeline | None: The timeline this item represents, None if the
                MediaPoolItem is not a timeline clip.

        Raises:
            APIVersionError: If Resolve version < 21.0.4

        Version:
            Added in DaVinci Resolve 21.0.4
        """
        from pybmd.timeline import Timeline

        timeline = self._media_pool_item.GetTimeline()
        if not timeline:
            return None
        return Timeline(timeline)

    ##############################################################################################################################
    # Add at DR 21.1.0

    @requires_resolve_version(added_in="21.1.0")
    def get_transcription(
        self, use_nested_clip_transcription: bool = False
    ) -> "Transcription | dict":
        """Returns transcription data for the MediaPoolItem, if available.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites; returns an empty dict if no transcription is available.

        Args:
            use_nested_clip_transcription (bool, optional): Returns the transcription of
                nested clips instead. Defaults to False.

        Returns:
            Transcription | dict: Transcription data. An empty dict when no
                transcription is available. Refer to 'Transcription' section for details.

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        from pybmd.settings import Transcription

        transcription = self._media_pool_item.GetTranscription(
            use_nested_clip_transcription
        )
        if not transcription:
            return {}
        return Transcription(**transcription)

    @requires_resolve_version(added_in="21.1.0")
    def set_audio_mapping(self, audio_mapping: str) -> bool:
        """Sets the audio mapping of the MediaPoolItem from a JSON string.

        Args:
            audio_mapping (str): json formatted string. Check 'Audio Mapping' section
                for more information.

        Returns:
            bool: Returns True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._media_pool_item.SetAudioMapping(audio_mapping)

    ##############################################################################################################################
    # Add at DR 21.1.2

    @requires_resolve_version(added_in="21.1.2")
    def get_photo_album(self) -> "PhotoAlbum | None":
        """Returns the photo album this media pool item represents.

        Returns:
            PhotoAlbum | None: the photo album, None if the item is not a photo album clip

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.photo_album import PhotoAlbum

        photo_album = self._media_pool_item.GetPhotoAlbum()
        if photo_album is None:
            return None
        return PhotoAlbum(photo_album)

    @requires_resolve_version(added_in="21.1.2")
    def get_parent_folder(self) -> "Folder":
        """Returns the media pool folder that contains this item.

        Returns:
            Folder: the containing folder

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.folder import Folder

        return Folder(self._media_pool_item.GetParentFolder())

    @requires_resolve_version(added_in="21.1.2")
    def export_frame(
        self,
        frame_offset: int,
        export_frame_options: "ExportFrameOptions | dict | None" = None,
    ) -> "ExportFrameResult | dict":
        """Exports a frame of the clip as a still image.

        Args:
            frame_offset (int): 0-based offset from the start of the clip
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
            result = self._media_pool_item.ExportFrame(frame_offset)
        else:
            if not isinstance(export_frame_options, dict):
                export_frame_options = export_frame_options.model_dump(
                    exclude_none=True
                )
            result = self._media_pool_item.ExportFrame(
                frame_offset, export_frame_options
            )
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

        Each entry in ``frames`` is a 0-based offset from the start of the clip. Pass a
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
            result = self._media_pool_item.ExportThumbnails(resolved_frames)
        else:
            if not isinstance(export_thumbnails_options, dict):
                export_thumbnails_options = export_thumbnails_options.model_dump(
                    exclude_none=True
                )
            result = self._media_pool_item.ExportThumbnails(
                resolved_frames, export_thumbnails_options
            )
        if not result:
            return {}
        return ExportThumbnailsResult(**result)

    @requires_resolve_version(added_in="21.1.2")
    def set_transcription(self, transcription: "Transcription | dict") -> bool:
        """Replaces the transcription of the MediaPoolItem.

        Studio-only. ``segments`` must not be empty (use :meth:`clear_transcription`
        to remove a transcription), every segment needs a non-empty ``words`` list and
        segments must be in ascending, non-overlapping timecode order. Missing word
        timings are interpolated. A timeline is transcribed as a nested clip. Refer to
        DaVinci Resolve's 'Setting a Transcription' section for all rules.

        Args:
            transcription (Transcription | dict): the new transcription, in the format
                returned by :meth:`get_transcription`

        Returns:
            bool: Returns True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        if not isinstance(transcription, dict):
            transcription = transcription.model_dump(exclude_none=True)
        return self._media_pool_item.SetTranscription(transcription)

    ##############################################################################################################################
    # Add at DR 21.2.2

    @requires_resolve_version(added_in="21.2.2")
    def get_compound_clip(self) -> Optional["CompoundClip"]:
        """Returns the :class:`~pybmd.compound_clip.CompoundClip` exposing the inner
        tracks and items if this media pool item is a compound clip.

        Returns:
            CompoundClip | None: the compound clip object, or None if this item is not
                a compound clip

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        from pybmd.compound_clip import CompoundClip

        compound_clip = self._media_pool_item.GetCompoundClip()
        if compound_clip is None:
            return None
        return CompoundClip(compound_clip)
