from dataclasses import dataclass
from dataclasses import asdict
from typing import Dict, List, Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from pybmd.compound_clip import CompoundClip
    from pybmd.export_type import LUT_Export_Type
    from pybmd.settings import (
        AudioLevelsInfo,
        CDL,
        CopyAttributesOptions,
        ExportFrameOptions,
        ExportFrameResult,
        ExportThumbnailsOptions,
        ExportThumbnailsResult,
        FadeInfo,
        FlattenMulticamGradeOption,
        MarkerColorName,
        MarkerInfo,
        OutputBlanking,
        RemoveSilenceOptions,
        SmartSwitchSettings,
        SpeedOptions,
        ThumbnailFrame,
        TimelineItemPosition,
        TimelineItemProperties,
        TransitionOptions,
    )

from pybmd._wrapper_base import WrapperBase
from pybmd.color_group import ColorGroup
from pybmd.decorators import requires_resolve_version, minimum_resolve_version
from pybmd.effect import Effect

from pybmd.fusion_comp import FusionComp
from pybmd.graph import Graph
from pybmd.media_pool_item import MediaPoolItem

from enum import Enum


class VersionType(Enum):
    """VersionType."""

    LOCAL = 0
    REMOTE = 1


@dataclass
class CDL_Map:
    """CDL_Map"""

    NodeIndex: str
    Slope: str
    Offset: str
    Power: str
    Saturation: str


@dataclass
class MagicMask_Mode:
    """MagicMask_Mode."""

    Forward = "F"
    Backward = "B"
    Bidirection = "BI"


class TimelineItem(WrapperBase):
    """TimelineItem Object"""

    def __init__(self, timeline_item):
        super(TimelineItem, self).__init__(timeline_item)
        self._timeline_item = self._object

    def __repr__(self) -> str:
        return f"Timeline Item: {self.get_name()}"

    def get_markers(self) -> Dict[int, "MarkerInfo"]:
        """Returns a dict (frameId -> MarkerInfo) of all markers on the timeline item.

        Note:
            Since DaVinci Resolve 21.2.2, marker functions use clip-relative frames on
            stills, single-frame clips, and adjustment clips.

        Returns:
            Dict[int, MarkerInfo]: mapping of integer frame offset to :class:`~pybmd.settings.MarkerInfo`
        """
        from pybmd.settings import MarkerInfo

        markers = self._timeline_item.GetMarkers() or {}
        return {int(frame_id): MarkerInfo(**info) for frame_id, info in markers.items()}

    def add_flag(self, color: str) -> bool:
        """Adds a flag with given color (string)."""
        return self._timeline_item.AddFlag(color)

    def add_fusion_comp(self) -> "FusionComp":
        """Adds a new Fusion composition associated with the timeline item."""
        return FusionComp(self._timeline_item.AddFusionComp())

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

        Note:
            Since DaVinci Resolve 21.2.2, marker functions use clip-relative frames on
            stills, single-frame clips, and adjustment clips.

        Args:
            frame_id (int): frame position of the marker
            color (MarkerColorName | str): color of the marker
            name (str): name of the marker
            note (str): note of the marker
            duration (int): duration of the marker, count by frames.
            custom_data (str, optional): optional custom data attached to the marker.
                Defaults to None.

        Returns:
            bool: True if successful, False otherwise.
        """
        if custom_data is None:
            return self._timeline_item.AddMarker(frame_id, color, name, note, duration)
        return self._timeline_item.AddMarker(
            frame_id, color, name, note, duration, custom_data
        )

    def add_take(
        self, media_pool_item: MediaPoolItem, start_frame: int, end_frame: int
    ) -> bool:
        """Adds mediaPoolItem as a new take. Initializes a take selector for the timeline item if needed. By default, the full clip extents is added.

        Args:
            media_pool_item (MediaPoolItem): MediaPoolItem object to add as a new take.
            start_frame (int): start frame of the take.
            end_frame (int): end frame of the take.

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline_item.AddTake(
            media_pool_item._media_pool_item, start_frame, end_frame
        )

    def add_version(self, version_name: str, version_type: VersionType) -> bool:
        """Adds a new color version for a video clip based on versionType

        Args:
            version_name (str): version name
            version_type (VersionType): version type object

        Returns:
            bool: True if successful, False otherwise.
        """
        return self._timeline_item.AddVersion(version_name, version_type.value)

    def clear_clip_color(self) -> bool:
        """Clears the item color."""
        return self._timeline_item.ClearClipColor()

    def clear_flags(self, color) -> bool:
        """Clears all flags of a given color.if color is empty, all flags are cleared."""
        return self._timeline_item.ClearFlags(color)

    def copy_grades(self, target_timeline_items: List["TimelineItem"]) -> bool:
        """
        Copies the current node stack layer grade to the same layer for each item in target_timeline_items.
        Returns True if successful.
        """
        timeline_item_list = []
        for timeline_item in target_timeline_items:
            timeline_item_list.append(timeline_item._timeline_item)
        return self._timeline_item.CopyGrades(timeline_item_list)

    def delete_fusion_comp_by_name(self, comp_name: str) -> bool:
        """Deletes the named Fusion composition."""
        return self._timeline_item.DeleteFusionCompByName(comp_name)

    def delete_marker_at_frame(self, frame_num: int) -> bool:
        """Delete marker at frame_num from the timeline item."""
        return self._timeline_item.DeleteMarkerAtFrame(frame_num)

    def delete_marker_by_custom_data(self, custom_data) -> bool:
        """Delete first matching marker with specified customData."""
        return self._timeline_item.DeleteMarkerByCustomData(custom_data)

    def delete_marker_by_color(self, color: str) -> bool:
        """
        Delete all markers of the specified color from the timeline item.
        "All" as argument deletes all color markers.
        """
        # The API is DeleteMarkersByColor. pybmd used to call DeleteMarkerByColor,
        # which does not exist, so this method raised "'NoneType' object is not callable".
        return self._timeline_item.DeleteMarkersByColor(color)

    def delete_markers_by_color(self, color: str) -> bool:
        """Delete all markers of the specified color from the timeline item.

        Alias for :meth:`delete_marker_by_color` matching Resolve's
        ``DeleteMarkersByColor`` name. ``"All"`` deletes all markers.
        """
        return self._timeline_item.DeleteMarkersByColor(color)

    def update_marker_custom_data(self, frame_id: int, custom_data: str) -> bool:
        """Updates the customData of the marker at the given frame offset.

        customData is not shown in the UI; scripts can use it to attach their own data
        to markers.

        Args:
            frame_id (int): frame offset of the marker
            custom_data (str): new custom data

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline_item.UpdateMarkerCustomData(frame_id, custom_data)

    def delete_take_by_index(self, index: int) -> bool:
        """Deletes a take by index, 1 <= idx <= number of takes."""
        return self._timeline_item.DeleteTakeByIndex(index)

    def delete_version_by_name(
        self, version_name: str, version_type: VersionType
    ) -> bool:
        """Deletes a color version by name and versionType

        Args:
            version_name (str): version name to delete
            version_type (VersionType): VersionType object

        Returns:
            bool: true if successful, false otherwise.
        """
        return self._timeline_item.DeleteVersionByName(version_name, version_type.value)

    def export_fusion_comp(self, path: str, comp_index: int) -> bool:
        """Exports the Fusion composition based on given compIndex to the path provided."""
        return self._timeline_item.ExportFusionComp(str(path), comp_index)

    def finalize_take(self) -> bool:
        """Finalizes take selection."""
        return self._timeline_item.FinalizeTake()

    def get_clip_color(self) -> str:
        """Returns the item color."""
        return self._timeline_item.GetClipColor()

    def get_current_version(self) -> dict:
        """returns the current version of the timeline item"""
        return self._timeline_item.GetCurrentVersion()

    def get_duration(self, subframe_precision: bool = False) -> int | float:
        # Change at 19.0.2
        """Returns the item duration."""
        return self._timeline_item.GetDuration(subframe_precision)

    def get_end(self, subframe_precision: bool = False) -> int | float:
        # Change at 19.0.2
        """Returns the end frame position on the timeline."""
        return self._timeline_item.GetEnd(subframe_precision)

    def get_flag_list(self) -> list:
        """Returns the end frame position on the timeline."""
        return self._timeline_item.GetFlagList()

    def get_fusion_comp_by_index(self, comp_index: int) -> "FusionComp":
        """
        Returns the Fusion composition object based on given compIndex.
        1 <= compIndex <= timelineItem.get_fusion_comp_count()
        """
        return FusionComp(self._timeline_item.GetFusionCompByIndex(comp_index))

    def get_fusion_comp_by_name(self, comp_name: str) -> "FusionComp":
        """Returns the Fusion composition object based on given comp_name."""
        return FusionComp(self._timeline_item.GetFusionCompByName(comp_name))

    def get_fusion_comp_count(self) -> int:
        """Returns number of Fusion compositions associated with the timeline item."""
        return self._timeline_item.GetFusionCompCount()

    def get_fusion_comp_name_list(self) -> list:
        """Returns a list of Fusion composition names associated with the timeline item."""
        return self._timeline_item.GetFusionCompNameList()

    def get_left_offset(self, subframe_precision: bool = False) -> int | float:
        ### Change at 19.0.2
        """Returns the maximum extension by frame for clip from left side.

        Note:
            Since DaVinci Resolve 21.2.1, only supported for media-backed items;
            use :meth:`get_start` / :meth:`get_end` for non-media-backed items
            such as Fusion compositions, generators and adjustment clips.
        """
        return self._timeline_item.GetLeftOffset(subframe_precision)

    def get_marker_by_custom_data(self, custom_data: str) -> Optional["MarkerInfo"]:
        """Returns marker info for the first matching marker with specified customData.

        Returns:
            MarkerInfo | None: matching marker info, or None if not found
        """
        from pybmd.settings import MarkerInfo

        info = self._timeline_item.GetMarkerByCustomData(custom_data)
        if not info:
            return None
        return MarkerInfo(**info)

    def get_marker_custom_data(self, frame_id: int) -> str:
        """Returns customData string for the marker at given frameId position."""
        return self._timeline_item.GetMarkerCustomData(frame_id)

    def get_media_pool_item(self) -> "MediaPoolItem":
        """Returns the media pool item corresponding to the timeline item if one exists.

        Returns:
            MediaPoolItem: media pool item object
        """
        return MediaPoolItem(self._timeline_item.GetMediaPoolItem())

    def get_name(self) -> str:
        """Returns the item name."""
        return self._timeline_item.GetName()

    @requires_resolve_version(added_in="20.2.0")
    def set_name(self, name: str) -> bool:
        """Sets the clip's name to the specified string.

        Args:
            name (str): The new name for the timeline item

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 20.2.0

        Version:
            Added in DaVinci Resolve 20.2.0
        """
        return self._timeline_item.SetName(name)

    @requires_resolve_version(
        deprecated_in="21.1.0",
        moved_to="TimelineItem.get_properties",
        notes="Use get_properties() and index into the returned dict instead",
    )
    def get_property(self, property_key: str | None = None) -> str | dict:
        """returns the value of the specified key.

        if no key is specified, the method returns a dictionary(python) or table(lua) for all supported keys

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, use
            :meth:`get_properties` and index into the returned dict instead.
        """
        return self._timeline_item.GetProperty(property_key)

    def get_right_offset(self, subframe_precision: bool = False) -> int | float:
        ### Change at 19.0.2
        """Returns the maximum extension by frame for clip from right side.

        Note:
            Since DaVinci Resolve 21.2.1, only supported for media-backed items;
            use :meth:`get_start` / :meth:`get_end` for non-media-backed items
            such as Fusion compositions, generators and adjustment clips.
        """
        return self._timeline_item.GetRightOffset(subframe_precision)

    def get_selected_take_index(self) -> int:
        """Returns the index of the currently selected take, or 0 if the clip is not a take selector."""
        return self._timeline_item.GetSelectedTakeIndex()

    def get_start(self, subframe_precision: bool = False) -> int | float:
        ### Change at 19.0.2
        """Returns the start frame position on the timeline."""
        return self._timeline_item.GetStart(subframe_precision)

    def get_stereo_convergence_values(self) -> dict:
        """Returns a dict (offset -> value) of keyframe offsets and respective convergence values."""
        return self._timeline_item.GetStereoConvergenceValues()

    def get_stereo_left_floating_window_params(self) -> dict:
        """For the LEFT eye -> returns a dict (offset -> dict) of keyframe offsets and respective floating window params.
        Value at particular offset includes the left, right, top and bottom floating window values."""
        return self._timeline_item.GetStereoLeftFloatingWindowParams()

    def get_stereo_right_floating_window_params(self) -> dict:
        """For the RIGHT eye -> returns a dict (offset -> dict) of keyframe offsets and respective floating window params.
        Value at particular offset includes the left, right, top and bottom floating window values."""
        return self._timeline_item.GetStereoRightFloatingWindowParams()

    def get_take_by_index(self, index) -> dict:
        """Returns a dict (keys "startFrame", "endFrame" and "mediaPoolItem") with take info for specified index."""
        return self._timeline_item.GetTakeByIndex(index)

    def get_takes_count(self) -> int:
        """Returns the number of takes in take selector, or 0 if the clip is not a take selector."""
        return self._timeline_item.GetTakesCount()

    def get_version_name_list(self, version_type: VersionType) -> list:
        """Returns a list of all color versions for the given versionType.

        Args:
            version_type (VersionType): VersionType object

        Returns:
            list: list of version names
        """
        return self._timeline_item.GetVersionNameList(version_type.value)

    def import_fusion_comp(self, path: str) -> "FusionComp":
        """Imports a Fusion composition from given file path by creating and adding a new composition for the item.

        Args:
            path (str): path to the Fusion composition file

        Returns:
            FusionComp: Fusion composition object
        """
        return FusionComp(self._timeline_item.ImportFusionComp(str(path)))

    def load_fusion_comp_by_name(self, comp_name: str) -> "FusionComp":
        """Loads the named Fusion composition as the active composition."""
        return FusionComp(self._timeline_item.LoadFusionCompByName(comp_name))

    def load_version_by_name(
        self, version_name: str, version_type: VersionType
    ) -> bool:
        """Loads a named color version as the active version.

        Args:
            version_name (str): version name to load
            version_type (VersionType): VersionType object

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline_item.LoadVersionByName(version_name, version_type.value)

    def rename_fusion_comp_by_name(self, old_name: str, new_name: str) -> bool:
        """Renames the Fusion composition identified by oldName."""
        return self._timeline_item.RenameFusionCompByName(old_name, new_name)

    def rename_version_by_name(
        self, old_name: str, new_name: str, version_type: VersionType
    ) -> bool:
        """Renames the color version identified by oldName and versionType"""
        return self._timeline_item.RenameVersionByName(
            old_name, new_name, version_type.value
        )

    def select_take_by_index(self, index: int) -> bool:
        """Selects a take by index, 1 <= idx <= number of takes."""
        return self._timeline_item.SelectTakeByIndex(index)

    def set_cdl(self, cdl_map: "CDL | CDL_Map | dict") -> bool:
        """Sets the color correction lookup (CDL) for the timeline item.

        Args:
            cdl_map (CDL | CDL_Map | dict): ``NodeIndex``, ``Slope``, ``Offset``,
                ``Power`` and ``Saturation``

        Returns:
            bool: True if successful, False otherwise
        """
        # The API is SetCDL. pybmd used to call SetCdl, which does not exist, so this
        # method raised "'NoneType' object is not callable".
        if isinstance(cdl_map, dict):
            cdl_dict = cdl_map
        elif isinstance(cdl_map, CDL_Map):
            cdl_dict = asdict(cdl_map)
        else:
            cdl_dict = cdl_map.model_dump(exclude_none=True)
        return self._timeline_item.SetCDL(cdl_dict)

    def set_clip_color(self, color_name: str) -> bool:
        """Sets the item color based on the colorName (string)."""
        return self._timeline_item.SetClipColor(color_name)

    # Remove at DR 19.0.0
    @requires_resolve_version(removed_in="19.0.0")
    def set_lut(self, node_index: int, lutpath: str) -> bool:
        """Sets LUT on the node mapping the nodeIndex provided

        Args:
            node_index (int): 1 <= nodeIndex <= total number of nodes.
            lutpath (str): can be an absolute path, or a relative path (based off custom LUT paths or the master LUT path).

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline_item.SetLUT(node_index, str(lutpath))

    ####################################################################################################################
    # add in davinci resolve 17.4.6

    @requires_resolve_version(added_in="17.4.6", removed_in="19.0.0")
    def get_num_node(self) -> int:
        """Returns the number of nodes in the current graph for the timeline item"""
        return self._timeline_item.GetNumNode()

    @requires_resolve_version(added_in="17.4.6", removed_in="19.0.0")
    def get_lut(self, node_index: int) -> str:
        """Gets relative LUT path based on the node index provided

        Args:
            node_index (int): 1 <= nodeIndex <= total number of nodes.

        Returns:
            str: lut path
        """
        return self._timeline_item.GetLUT(node_index)

    ##########################################################################################################################
    # Add at DR18.0.0

    @requires_resolve_version(added_in="18.0.0")
    def update_sidecar(self) -> bool:
        """Updates sidecar file for BRAW clips or RMD file for R3D clips."""
        return self._timeline_item.UpdateSidecar()

    @requires_resolve_version(added_in="18.0.0")
    def get_unique_id(self) -> str:
        """Returns a unique ID for the timeline item"""
        return self._timeline_item.GetUniqueId()

    ##########################################################################################################################
    # Add at DR18.5.0 Beta

    # Remove at DR 19.1.0
    @requires_resolve_version(added_in="18.5.0", removed_in="19.1.0")
    def apply_arri_cdl_lut(self) -> bool:
        """Applies ARRI CDL and LUT.

        Returns:
            bool: Returns True if successful, False otherwise.
        """
        return self._timeline_item.ApplyArriCdlLut()

    @minimum_resolve_version("18.5.0")
    def set_clip_enabled(self, bool_value: bool) -> bool:
        """Sets clip enabled based on argument.

        Note:
            Since DaVinci Resolve 21.2.2, this also works for items inside a compound
            clip that is not open in a timeline view.

        Args:
            bool_value (bool): Sets clip enabled based on argument.

        Returns:
            bool: True for clip is enabled
        """
        return self._timeline_item.SetClipEnabled(bool_value)

    @minimum_resolve_version("18.5.0")
    def get_clip_enabled(self) -> bool:
        """Gets clip enabled status.

        Returns:
            bool: clip enabled status
        """
        return self._timeline_item.GetClipEnabled()

    @minimum_resolve_version("18.5.0")
    def load_burn_in_preset(self, preset_name: str) -> bool:
        """Loads user defined data burn in preset for clip when supplied presetName (string). Returns true if successful.

        Args:
            preset_name (str): burn-in preset name

        Returns:
            bool: Returns true if successful
        """
        return self._timeline_item.LoadBurnInPreset(preset_name)

    # Remove at DR 19.0.0
    @requires_resolve_version(added_in="18.5.0", removed_in="19.0.0")
    def get_node_label(self, node_index: int) -> str:
        """Returns the label of the node at nodeIndex.

        Args:
            node_index (int): node index

        Returns:
            str: node label
        """
        return self._timeline_item.GetNodeLabel(node_index)

    ##############################################################################################################################
    # Add at DR18.5.0

    @minimum_resolve_version("18.5.0")
    def create_magic_mask(self, mode: MagicMask_Mode) -> bool:
        """Returns True if magic mask was created successfully, False otherwise.

        Args:
            mode (MagicMask_Mode): mode

        Returns:
            bool: Returns True if magic mask was created successfully, False otherwise.
        """
        return self._timeline_item.CreateMagicMask(mode)

    @minimum_resolve_version("18.5.0")
    def regenerate_magic_mask(self) -> bool:
        """Returns True if magic mask was regenerated successfully, False otherwise.

        Returns:
            bool: Returns True if magic mask was regenerated successfully, False otherwise.
        """
        return self._timeline_item.RegenerateMagicMask()

    @minimum_resolve_version("18.5.0")
    def stabilize(self) -> bool:
        """Returns True if stabilization was successful, False otherwise

        Returns:
            bool: Returns True if stabilization was successful, False otherwise
        """
        return self._timeline_item.Stabilize()

    @minimum_resolve_version("18.5.0")
    def smart_reframe(self) -> bool:
        """Performs Smart Reframe.

        Smart Reframe repositions the subject within the item's existing frame; it does
        not crop or rescale. To reframe to another aspect ratio, first set the timeline
        resolution and its "timelineInputResMismatchBehavior" to "scaleToCrop". Since
        DaVinci Resolve 21.1.1 this is non-blocking: poll
        ``Project.get_smart_reframe_status`` for progress.

        Returns:
            bool: _descriReturns True if successful, False otherwise.
        """
        return self._timeline_item.SmartReframe()

    ##############################################################################################################################
    # Add at DR 19.0.0

    @requires_resolve_version(added_in="19.0.0")
    def get_node_graph(self, layer_index: int) -> "Graph":
        """Returns the clip's node graph object

        Args:
            layer_index (int):  1 <= layer_index <= project.GetSetting("nodeStackLayers").

        Returns:
            Graph: The clip's node graph object at layer_index. Returns the first layer if layer_index is skipped.

        Raises:
            APIVersionError: If Resolve version < 19.0.0

        Version:
            Added in DaVinci Resolve 19.0.0
        """
        return Graph(self._timeline_item.GetNodeGraph(layer_index))

    @minimum_resolve_version("19.0.0")
    def get_color_group(self) -> "ColorGroup":
        """Returns the clip's color group if one exists.

        Returns:
            ColorGroup: the clip's color group
        """
        return ColorGroup(self._timeline_item.GetColorGroup())

    @minimum_resolve_version("19.0.0")
    def assign_to_color_group(self, color_group: ColorGroup) -> bool:
        """Returns True if TiItem to successfully assigned to given ColorGroup.

        Args:
            color_group (ColorGroup): ColorGroup must be an existing group in the current project.

        Returns:
            bool: Returns True if TiItem to successfully assigned to given ColorGroup.
        """
        return self._timeline_item.AssignToColorGroup(color_group._object)

    @minimum_resolve_version("19.0.0")
    def remove_from_color_group(self) -> bool:
        """Returns True if the TiItem is successfully removed from the ColorGroup it is in.

        Returns:
            bool: Returns True if the TiItem is successfully removed from the ColorGroup it is in.
        """
        return self._timeline_item.RemoveFromColorGroup()

    @minimum_resolve_version("19.0.0")
    def export_LUT(self, export_type: "LUT_Export_Type", export_path: str) -> bool:
        """Exports LUTs from tiItem

        Args:
            export_type (LUT_Export_Type): export lut type
            export_path (str): Saves generated LUT in the provided 'path' (string). 'path' should include the intended file name.If an empty or incorrect extension is provided, the appropriate extension (.cube/.vlt) will be appended at the end of the path.

        Returns:
            bool: Returns True if successful, False otherwise.
        """

        return self._timeline_item.ExportLUT(export_type.value, export_path)

    @requires_resolve_version(
        added_in="19.0.0",
        deprecated_in="21.1.0",
        moved_to="TimelineItem.set_properties",
        notes="Use set_properties({property_key: property_value}) instead",
    )
    def set_property(self, property_key: str, property_value) -> bool:
        """Sets the value of property "propertyKey" to value "propertyValue".

        Refer to "Looking up Timeline item properties" for more information.

        Args:
            property_key (str): The property key to set
            property_value: The value to set for the property

        Returns:
            bool: True if successful, False otherwise

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, use
            ``set_properties({property_key: property_value})`` instead.
        """
        return self._timeline_item.SetProperty(property_key, property_value)

    @minimum_resolve_version("19.0.0")
    def get_linked_items(self) -> List["TimelineItem"]:
        """Returns a list of linked timeline items.

        Returns:
            List[TimelineItem]: a list of linked timeline items.
        """
        timeline_item_list = list()
        for value in self._timeline_item.GetLinkedItems():
            timeline_item_list.append(TimelineItem(value))
        return timeline_item_list

    @minimum_resolve_version("19.0.0")
    def get_track_type_and_index(self) -> Tuple[str, int]:
        """Returns a list of two values that correspond to the TimelineItem's trackType (string) and trackIndex (int) respectively.

        Returns:
            Tuple[str,int]: trackType is one of {"audio", "video", "subtitle"},1 <= trackIndex <= Timeline.GetTrackCount(trackType)

        """
        return tuple(self._timeline_item.GetTrackTypeAndIndex())

    ##############################################################################################################################
    # Add at DR 19.0.1

    @requires_resolve_version(added_in="19.0.1")
    def get_source_audio_channel_mapping(self) -> str:
        """Returns a string with TimelineItem's audio mapping information.

        Returns:
            str: json formatted string

        Raises:
            APIVersionError: If Resolve version < 19.0.1

        Version:
            Added in DaVinci Resolve 19.0.1
        """
        return self._timeline_item.GetSourceAudioChannelMapping()

    ##############################################################################################################################
    # Add at DR 19.0.2

    @requires_resolve_version(added_in="19.0.2")
    def get_source_end_frame(self) -> int:
        """Returns the end frame position of the media pool clip in the timeline clip.

        Returns:
            int: end frame position of the media pool clip

        Raises:
            APIVersionError: If Resolve version < 19.0.2

        Version:
            Added in DaVinci Resolve 19.0.2
        """
        return self._timeline_item.GetSourceEndFrame()

    @requires_resolve_version(added_in="19.0.2")
    def get_source_end_time(self) -> float:
        """Returns the end time position of the media pool clip in the timeline clip.

        Returns:
            float: end time position of the media pool clip
        """
        return self._timeline_item.GetSourceEndTime()

    @requires_resolve_version(added_in="19.0.2")
    def get_source_start_frame(self) -> int:
        """Returns the start frame position of the media pool clip in the timeline clip.

        Returns:
            int: start frame position of the media pool clip
        """
        return self._timeline_item.GetSourceStartFrame()

    @requires_resolve_version(added_in="19.0.2")
    def get_source_start_time(self) -> float:
        """Returns the start time position of the media pool clip in the timeline clip.

        Returns:
            float: start time position of the media pool clip
        """
        return self._timeline_item.GetSourceStartTime()

    ##############################################################################################################################
    # Add at DR 19.1.0
    @minimum_resolve_version("19.1.0")
    def get_color_output_cache_enabled(self) -> bool:
        """Checks if color output cache is enabled for this timeline item.

        Returns:
            bool: True if color output cache is enabled, False otherwise
        """
        return self._timeline_item.GetIsColorOutputCacheEnabled()

    @minimum_resolve_version("19.1.0")
    def get_fusion_output_cache_enabled(self) -> bool:
        """Checks if fusion output cache is enabled for this timeline item.

        Returns:
            bool: True if fusion output cache is enabled or auto, False otherwise
        """
        return self._timeline_item.GetIsFusionOutputCacheEnabled()

    @requires_resolve_version(added_in="19.1.0")
    def set_color_output_cache(self, cache_value: str) -> bool:
        """Sets color output caching state. Equivalent to clip context menu action 'Render Cache Color Output'.

        Args:
            cache_enabled (str): Auto/ On/ Off

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline_item.SetColorOutputCache(cache_value)

    @requires_resolve_version(added_in="19.1.0")
    def set_fusion_output_cache(self, cache_value: str) -> bool:
        """Sets fusion output caching state. Equivalent to clip context menu action 'Render Cache Fusion Output'.

        Args:
            cache_enabled (str): Auto/ On/ Off

        Returns:
            bool: True if successful, False otherwise
        """
        return self._timeline_item.SetFusionOutputCache(cache_value)

    ##############################################################################################################################
    # Add at DR 20.1.0

    @requires_resolve_version(added_in="20.1.0")
    def get_voice_isolation_state(self) -> dict:
        """Returns the Voice Isolation State of the timeline item.

        Returns:
            dict: Dictionary with keys {'isEnabled': bool, 'amount': int}.
                  amount is in range of [0, 100]

        Raises:
            APIVersionError: If Resolve version < 20.1.0

        Version:
            Added in DaVinci Resolve 20.1.0
        """
        return self._timeline_item.GetVoiceIsolationState()

    @requires_resolve_version(added_in="20.1.0")
    def set_voice_isolation_state(self, voice_isolation_state: dict) -> bool:
        """Sets Voice Isolation state of the timeline item.

        Args:
            voice_isolation_state (dict): Dictionary with keys {'isEnabled': bool, 'amount': int}.
                                         amount must be in range of [0, 100]

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 20.1.0

        Version:
            Added in DaVinci Resolve 20.1.0
        """
        return self._timeline_item.SetVoiceIsolationState(voice_isolation_state)

    ##############################################################################################################################
    # Add at DR 20.2.0
    @requires_resolve_version(
        added_in="20.2.0", notes="Currently non-functional due to API issues"
    )
    def reset_all_node_colors(self) -> bool:
        """Reset node color for all nodes in the active version of the clip.

        Note:
            This API is currently non-functional due to issues in DaVinci Resolve.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 20.2.0

        Version:
            Added in DaVinci Resolve 20.2.0
            Note: Currently non-functional due to API issues
        """
        return self._timeline_item.ResetAllNodeColors()

    ##############################################################################################################################
    # Add at DR 21.1.0

    @requires_resolve_version(added_in="21.1.0")
    def get_type(self) -> str:
        """Returns the type of the item.

        Returns:
            str: one of "video", "audio", "generator" or "transition"

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.GetType()

    @requires_resolve_version(added_in="21.1.0")
    def get_properties(self) -> Dict:
        """Returns a dict with all supported item properties.

        This is the dict-based replacement for the single-key :meth:`get_property`.
        Refer to ``settings.TimelineItemProperties`` for the supported keys.

        Returns:
            Dict: all supported item properties

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.GetProperties()

    @requires_resolve_version(added_in="21.1.0")
    def set_properties(self, properties: "TimelineItemProperties | dict") -> bool:
        """Sets the item properties from the given dict of property keys and values.

        This is the dict-based replacement for the single-key :meth:`set_property`.

        Args:
            properties (TimelineItemProperties | dict): properties to set

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        if isinstance(properties, dict):
            properties_dict = properties
        else:
            properties_dict = properties.model_dump(exclude_none=True)
        return self._timeline_item.SetProperties(properties_dict)

    @requires_resolve_version(added_in="21.1.0")
    def get_fades(self) -> Dict:
        """Returns the fade durations of the item's video or audio fader.

        Which fader is addressed depends on the type of the item.

        Returns:
            Dict: ``{"FadeIn": int, "FadeOut": int}`` in frames

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.GetFades()

    @requires_resolve_version(added_in="21.1.0")
    def set_fades(self, fades: "FadeInfo | dict") -> bool:
        """Sets the fade durations of the item's video or audio fader.

        Which fader is addressed depends on the type of the item.

        Args:
            fades (FadeInfo | dict): ``{"FadeIn": int, "FadeOut": int}`` in frames

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        if isinstance(fades, dict):
            fades_dict = fades
        else:
            fades_dict = fades.model_dump(exclude_none=True)
        return self._timeline_item.SetFades(fades_dict)

    @requires_resolve_version(added_in="21.1.0")
    def get_speed(self) -> Dict:
        """Returns the clip speed options.

        Returns:
            Dict: speed options, refer to ``settings.SpeedOptions`` for the keys

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.GetSpeed()

    @requires_resolve_version(added_in="21.1.0")
    def set_speed(self, speed_options: "SpeedOptions | dict") -> bool:
        """Sets the clip speed.

        Args:
            speed_options (SpeedOptions | dict): speed options. A ``Percentage`` of
                ``0.0`` freezes the frame.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        if isinstance(speed_options, dict):
            options_dict = speed_options
        else:
            options_dict = speed_options.model_dump(exclude_none=True)
        return self._timeline_item.SetSpeed(options_dict)

    @requires_resolve_version(added_in="21.1.0")
    def get_output_blanking(self) -> Dict:
        """Returns the output blanking for the clip.

        Note:
            The returned dict is **empty** when the clip uses the timeline's output
            blanking. Use :meth:`get_use_timeline_for_output_blanking` to tell the two
            cases apart.

        Returns:
            Dict: blanking in pixels, with the keys ``"Top"``, ``"Bottom"``,
                ``"Left"`` and ``"Right"``, or ``{}``

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.GetOutputBlanking()

    @requires_resolve_version(added_in="21.1.0")
    def set_output_blanking(self, output_blanking: "OutputBlanking | dict") -> bool:
        """Sets the output blanking for the clip.

        Note:
            The clip must have its own blanking enabled first - call
            ``set_use_timeline_for_output_blanking(False)``, otherwise this returns False.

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
        return self._timeline_item.SetOutputBlanking(blanking_dict)

    @requires_resolve_version(added_in="21.1.0")
    def get_use_timeline_for_output_blanking(self) -> bool:
        """Gets the flag that makes the clip use the timeline's output blanking.

        Returns:
            bool: True when the clip uses the timeline's output blanking

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.GetUseTimelineForOutputBlanking()

    @requires_resolve_version(added_in="21.1.0")
    def set_use_timeline_for_output_blanking(
        self, use_timeline_output_blanking: bool
    ) -> bool:
        """Sets the flag that makes the clip use the timeline's output blanking.

        Args:
            use_timeline_output_blanking (bool): True to use the timeline's output
                blanking, False to use the clip's own

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.SetUseTimelineForOutputBlanking(
            use_timeline_output_blanking
        )

    @requires_resolve_version(added_in="21.1.0")
    def add_transition(
        self, transition_options: "TransitionOptions | dict"
    ) -> Optional["TimelineItem"]:
        """Adds a transition to the start or end of this item.

        Args:
            transition_options (TransitionOptions | dict): transition options, e.g.
                ``{"type": "Cross Dissolve", "category": "simple", "position": "end"}``

        Returns:
            TimelineItem | None: the created transition item, None on failure

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        if isinstance(transition_options, dict):
            options_dict = transition_options
        else:
            options_dict = transition_options.model_dump(exclude_none=True)
        transition_item = self._timeline_item.AddTransition(options_dict)
        if transition_item is None:
            return None
        return TimelineItem(transition_item)

    @requires_resolve_version(added_in="21.1.0")
    def flatten_multicam(self, grade_option: "FlattenMulticamGradeOption") -> bool:
        """Flattens the multicam timeline item, using the given grade source.

        Args:
            grade_option (FlattenMulticamGradeOption): which grade to keep

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.FlattenMulticam(grade_option.value)

    @requires_resolve_version(added_in="21.1.0")
    def perform_multicam_smart_switch(
        self, smart_switch_settings: "SmartSwitchSettings | dict"
    ) -> bool:
        """Performs Multicam SmartSwitch on the multicam timeline item.

        Studio-only. Refer to DaVinci Resolve's "Studio and AI Scripting APIs"
        prerequisites; returns False if requirements are not met.

        Args:
            smart_switch_settings (SmartSwitchSettings | dict): SmartSwitch settings

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        if isinstance(smart_switch_settings, dict):
            settings_dict = smart_switch_settings
        else:
            settings_dict = smart_switch_settings.model_dump(exclude_none=True)
        return self._timeline_item.PerformMulticamSmartSwitch(settings_dict)

    @requires_resolve_version(added_in="21.1.0")
    def set_source_audio_channel_mapping(self, audio_mapping: str) -> bool:
        """Sets the source audio channel mapping of the item.

        Counterpart of :meth:`get_source_audio_channel_mapping`.

        Args:
            audio_mapping (str): json formatted string describing the mapping

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        return self._timeline_item.SetSourceAudioChannelMapping(audio_mapping)

    ##############################################################################################################################
    # Add at DR 21.1.2

    @requires_resolve_version(added_in="21.1.2")
    def set_left_offset(
        self,
        offset: float,
        subframe_precision: bool = False,
        update_linked_items: bool = True,
    ) -> bool:
        """Moves the item's start edit point so that ``offset`` frames of media remain
        available before it (the value :meth:`get_left_offset` then returns).

        Note:
            Since DaVinci Resolve 21.2.1, only supported for media-backed items;
            fails for Fusion compositions, generators and adjustment clips. Use
            :meth:`set_start` / :meth:`set_end` to resize non-media-backed items.

        Args:
            offset (float): media frames to leave available on the left side
            subframe_precision (bool, optional): Allow fractional offsets for audio clips
                when the "Align audio edits to frame boundaries" preference is off.
                Defaults to False.
            update_linked_items (bool, optional): Adjust linked items too.
                Defaults to True.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._timeline_item.SetLeftOffset(
            offset, subframe_precision, update_linked_items
        )

    @requires_resolve_version(added_in="21.1.2")
    def set_right_offset(
        self,
        offset: float,
        subframe_precision: bool = False,
        update_linked_items: bool = True,
    ) -> bool:
        """Moves the item's end edit point so that ``offset`` frames of media remain
        available after it (the value :meth:`get_right_offset` then returns).

        Note:
            Since DaVinci Resolve 21.2.1, only supported for media-backed items;
            fails for Fusion compositions, generators and adjustment clips. Use
            :meth:`set_start` / :meth:`set_end` to resize non-media-backed items.

        Args:
            offset (float): media frames to leave available on the right side
            subframe_precision (bool, optional): Allow fractional offsets for audio clips
                when the "Align audio edits to frame boundaries" preference is off.
                Defaults to False.
            update_linked_items (bool, optional): Adjust linked items too.
                Defaults to True.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._timeline_item.SetRightOffset(
            offset, subframe_precision, update_linked_items
        )

    @requires_resolve_version(added_in="21.1.2")
    def get_position(
        self, subframe_precision: bool = False
    ) -> "TimelineItemPosition | dict":
        """Returns the item's absolute position on the timeline.

        Args:
            subframe_precision (bool, optional): Return a fractional ``startFrame``.
                Defaults to False.

        Returns:
            TimelineItemPosition | dict: ``trackType``, ``trackIndex`` and
                ``startFrame``, an empty dict if nothing was returned

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.settings import TimelineItemPosition

        position = self._timeline_item.GetPosition(subframe_precision)
        if not position:
            return {}
        return TimelineItemPosition(**position)

    @requires_resolve_version(added_in="21.1.2")
    def set_position(
        self,
        position: "TimelineItemPosition | dict",
        move_linked_items: bool = True,
        subframe_precision: bool = False,
    ) -> bool:
        """Moves the item on the timeline.

        Args:
            position (TimelineItemPosition | dict): ``trackIndex`` and/or ``startFrame``;
                omitted keys keep their current value, ``trackType`` is ignored
            move_linked_items (bool, optional): Move linked items too. Defaults to True.
            subframe_precision (bool, optional): Allow a fractional ``startFrame`` for
                audio clips when the "Align audio edits to frame boundaries" preference
                is off. Defaults to False.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        if not isinstance(position, dict):
            position = position.model_dump(exclude_none=True)
        return self._timeline_item.SetPosition(
            position, move_linked_items, subframe_precision
        )

    @requires_resolve_version(added_in="21.1.2")
    def add_effect(self, category: str, effect_id: str) -> Optional[Effect]:
        """Applies an effect to the item.

        Args:
            category (str): "fusion", "ofx" or "audio"
            effect_id (str): effect id, see ``Resolve.get_effects_list()``

        Returns:
            Effect | None: the applied effect, None on failure

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        effect = self._timeline_item.AddEffect(category, effect_id)
        if effect is None:
            return None
        return Effect(effect)

    @requires_resolve_version(added_in="21.1.2")
    def get_effects(self, category: str) -> List[Effect]:
        """Returns the effects of the given category applied to the item.

        Args:
            category (str): "fusion", "ofx" or "audio"

        Returns:
            List[Effect]: the applied effects, in order

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return [
            Effect(effect) for effect in self._timeline_item.GetEffects(category) or []
        ]

    @requires_resolve_version(added_in="21.1.2")
    def delete_effects(self, effects: List[Effect]) -> bool:
        """Removes the given effects from the item.

        Args:
            effects (List[Effect]): effects to remove

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._timeline_item.DeleteEffects([effect._effect for effect in effects])

    @requires_resolve_version(added_in="21.1.2")
    def export_frame(
        self,
        frame_offset: int,
        export_frame_options: "ExportFrameOptions | dict | None" = None,
    ) -> "ExportFrameResult | dict":
        """Exports a frame of the item as a still image.

        Args:
            frame_offset (int): 0-based offset from the start of the item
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
            result = self._timeline_item.ExportFrame(frame_offset)
        else:
            if not isinstance(export_frame_options, dict):
                export_frame_options = export_frame_options.model_dump(
                    exclude_none=True
                )
            result = self._timeline_item.ExportFrame(frame_offset, export_frame_options)
        if not result:
            return {}
        return ExportFrameResult(**result)

    @requires_resolve_version(added_in="21.1.2")
    def analyze_audio_levels(self, standard: str) -> "AudioLevelsInfo | dict":
        """Measures the loudness of the item.

        Args:
            standard (str): a mode name from ``Timeline.get_normalize_audio_modes()``,
                except the peak-only "Sample Peak Program" and "True Peak" modes

        Returns:
            AudioLevelsInfo | dict: ``TruePeak`` (dBFS) and ``Integrated`` (LUFS), -100.0
                when no level was measured. An empty dict if nothing was returned.

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.settings import AudioLevelsInfo

        levels = self._timeline_item.AnalyzeAudioLevels(standard)
        if not levels:
            return {}
        return AudioLevelsInfo(**levels)

    @requires_resolve_version(added_in="21.1.2")
    def copy_attributes(
        self,
        target_items: List["TimelineItem"],
        options: "CopyAttributesOptions | dict",
    ) -> bool:
        """Pastes the selected attributes of this item onto each target item, like the
        Edit page's "Paste Attributes".

        Works on the Edit and Cut pages.

        Args:
            target_items (List[TimelineItem]): items to paste onto
            options (CopyAttributesOptions | dict): which attributes to paste

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        if not isinstance(options, dict):
            options = options.model_dump(exclude_none=True)
        return self._timeline_item.CopyAttributes(
            [target_item._timeline_item for target_item in target_items], options
        )

    @requires_resolve_version(added_in="21.1.2")
    def ripple_delete_silence(
        self, remove_silence_options: "RemoveSilenceOptions | dict | None" = None
    ) -> bool:
        """Ripple deletes the silent parts of this audio item.

        Args:
            remove_silence_options (RemoveSilenceOptions | dict, optional): silence
                detection options. DaVinci Resolve defaults are used when omitted.
                Defaults to None.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        if remove_silence_options is None:
            return self._timeline_item.RippleDeleteSilence()
        if not isinstance(remove_silence_options, dict):
            remove_silence_options = remove_silence_options.model_dump(
                exclude_none=True
            )
        return self._timeline_item.RippleDeleteSilence(remove_silence_options)

    ##############################################################################################################################
    # Add at DR 21.2

    @requires_resolve_version(added_in="21.2")
    def export_thumbnails(
        self,
        frames: "List[int | ThumbnailFrame | dict]",
        export_thumbnails_options: "ExportThumbnailsOptions | dict | None" = None,
    ) -> "ExportThumbnailsResult | dict":
        """Renders the given frames into a single composited grid image.

        Each entry in ``frames`` is a 0-based offset from the start of the item. Pass a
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
            result = self._timeline_item.ExportThumbnails(resolved_frames)
        else:
            if not isinstance(export_thumbnails_options, dict):
                export_thumbnails_options = export_thumbnails_options.model_dump(
                    exclude_none=True
                )
            result = self._timeline_item.ExportThumbnails(
                resolved_frames, export_thumbnails_options
            )
        if not result:
            return {}
        return ExportThumbnailsResult(**result)

    @requires_resolve_version(added_in="21.2")
    def get_cdl(self, node_index: int) -> "CDL | dict":
        """Returns the ASC CDL equivalent of the primaries of the node at ``node_index``.

        Args:
            node_index (int): 1 <= node_index <= total number of nodes

        Returns:
            CDL | dict: CDL values for the node, or an empty dict if nothing was returned

        Raises:
            APIVersionError: If Resolve version < 21.2

        Version:
            Added in DaVinci Resolve 21.2
        """
        from pybmd.settings import CDL

        result = self._timeline_item.GetCDL(node_index)
        if not result:
            return {}
        return CDL(**result)

    @requires_resolve_version(added_in="21.2")
    def apply_auto_color(self) -> bool:
        """Analyses the clip and applies automatic balance and grade.

        Uses the frame at the playhead, or the clip's first frame when it is not the
        current item. Replaces any previous auto-color grade and clears legacy auto
        color values.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2

        Version:
            Added in DaVinci Resolve 21.2
        """
        return self._timeline_item.ApplyAutoColor()

    @requires_resolve_version(added_in="21.2")
    def set_auto_color_enabled(self, enabled: bool) -> bool:
        """Enables or disables the grade applied by a previous :meth:`apply_auto_color`.

        Args:
            enabled (bool): True to enable, False to disable

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2

        Version:
            Added in DaVinci Resolve 21.2
        """
        return self._timeline_item.SetAutoColorEnabled(enabled)

    @requires_resolve_version(added_in="21.2")
    def get_auto_color_enabled(self) -> Optional[bool]:
        """Returns whether auto color is applied and enabled.

        Returns:
            bool | None: True if enabled, False if disabled, None if no auto color
                has been applied

        Raises:
            APIVersionError: If Resolve version < 21.2

        Version:
            Added in DaVinci Resolve 21.2
        """
        return self._timeline_item.GetAutoColorEnabled()

    @requires_resolve_version(added_in="21.2")
    def clear_auto_color(self) -> bool:
        """Discards auto-color grades on the clip.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2

        Version:
            Added in DaVinci Resolve 21.2
        """
        return self._timeline_item.ClearAutoColor()

    ##############################################################################################################################
    # Add at DR 21.2.1

    @requires_resolve_version(added_in="21.2.1")
    def set_start(
        self,
        start_frame: float,
        subframe_precision: bool = False,
        update_linked_items: bool = True,
    ) -> bool:
        """Trims or extends the item's start to the given timeline frame.

        Works for all timeline items including non-media-backed items (Fusion
        compositions, generators, adjustment clips). Extending over adjacent items
        overwrites them.

        Args:
            start_frame (float): target start frame on the timeline
            subframe_precision (bool, optional): Allow fractional frames; otherwise
                aligned to whole frames. Defaults to False.
            update_linked_items (bool, optional): Adjust linked items too.
                Defaults to True.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.1

        Version:
            Added in DaVinci Resolve 21.2.1
        """
        return self._timeline_item.SetStart(
            start_frame, subframe_precision, update_linked_items
        )

    @requires_resolve_version(added_in="21.2.1")
    def set_end(
        self,
        end_frame: float,
        subframe_precision: bool = False,
        update_linked_items: bool = True,
    ) -> bool:
        """Trims or extends the item's end to the given timeline frame.

        Works for all timeline items including non-media-backed items (Fusion
        compositions, generators, adjustment clips). Extending over adjacent items
        overwrites them.

        Args:
            end_frame (float): target end frame on the timeline
            subframe_precision (bool, optional): Allow fractional frames; otherwise
                aligned to whole frames. Defaults to False.
            update_linked_items (bool, optional): Adjust linked items too.
                Defaults to True.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.1

        Version:
            Added in DaVinci Resolve 21.2.1
        """
        return self._timeline_item.SetEnd(
            end_frame, subframe_precision, update_linked_items
        )

    @requires_resolve_version(added_in="21.2.1")
    def decompose_in_place(self, decompose_linked_items: bool = False) -> bool:
        """Decomposes a compound clip in place, replacing it with its underlying clips.

        Mirrors the "Decompose in Place" UI action.

        Args:
            decompose_linked_items (bool, optional): Also decompose linked items.
                Defaults to False.

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.1

        Version:
            Added in DaVinci Resolve 21.2.1
        """
        return self._timeline_item.DecomposeInPlace(decompose_linked_items)

    ##############################################################################################################################
    # Add at DR 21.2.2

    @requires_resolve_version(added_in="21.2.2")
    def get_compound_clip(self) -> Optional["CompoundClip"]:
        """Returns the :class:`~pybmd.compound_clip.CompoundClip` exposing the inner
        tracks and items if this timeline item is a compound clip.

        Returns:
            CompoundClip | None: the compound clip object, or None if this item is not
                a compound clip

        Raises:
            APIVersionError: If Resolve version < 21.2.2

        Version:
            Added in DaVinci Resolve 21.2.2
        """
        from pybmd.compound_clip import CompoundClip

        compound_clip = self._timeline_item.GetCompoundClip()
        if compound_clip is None:
            return None
        return CompoundClip(compound_clip)
