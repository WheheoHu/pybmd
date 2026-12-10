from pathlib import Path
from typing import TYPE_CHECKING, List, Optional
import warnings

from multimethod import multimethod
from pybmd._wrapper_base import WrapperBase
from pybmd.decorators import (
    require_resolve_version_for_argument,
    requires_resolve_version,
)
from pybmd.error import APIDeprecationWarning
from pybmd.folder import Folder
from pybmd.media_pool_item import MediaPoolItem

from pybmd.timeline import Timeline
from pybmd.timeline_item import TimelineItem

from dataclasses import dataclass

if TYPE_CHECKING:
    from pybmd.photo_album import PhotoAlbum
    from pybmd.photo_album_item import PhotoAlbumItem
    from pybmd.settings import (
        AudioSyncSetting,
        ImportTimelineOptions,
        MulticamOptions,
    )
# TODO clip info for multi version compatible


@dataclass
class ClipInfo:
    """ClipInfo dataclass

    One entry of the ``clipInfo`` list taken by ``MediaPool.append_to_timeline`` and
    ``MediaPool.create_timeline_from_clips``. Only ``media_pool_item`` is required -
    every field left at ``None`` is omitted from the dict handed to DaVinci Resolve, so
    Resolve applies its own default (the whole clip, both video and audio, appended after
    the last clip).

    Args:
        media_pool_item (MediaPoolItem): clip to place
        start_frame (int, optional): first source frame. Defaults to None.
        end_frame (int, optional): last source frame. Defaults to None.
        media_type (int, optional): 1 - video only, 2 - audio only; None for both.
            Defaults to None.
        track_index (int, optional): target track. Defaults to None.
        record_frame (int | float, optional): timeline frame to place the clip at.
            Defaults to None.
    """

    media_pool_item: MediaPoolItem
    start_frame: int | None = None
    end_frame: int | None = None
    media_type: int | None = None
    track_index: int | None = None
    record_frame: int | float | None = None

    def to_dict(self) -> dict:
        clip_info: dict = {"mediaPoolItem": self.media_pool_item._media_pool_item}
        optional_keys = {
            "startFrame": self.start_frame,
            "endFrame": self.end_frame,
            "mediaType": self.media_type,
            "trackIndex": self.track_index,
            "recordFrame": self.record_frame,
        }
        clip_info.update(
            {key: value for key, value in optional_keys.items() if value is not None}
        )
        return clip_info


@dataclass
class ImportClipInfo:
    """ImportClipInfo dataclass

    One entry of the ``clipInfo`` list taken by ``MediaPool.import_media``. Used to
    import an image sequence as a single MediaPoolItem.
    """

    file_path: str
    start_index: int | None = None
    end_index: int | None = None

    def to_dict(self) -> dict:
        clip_info: dict = {"FilePath": self.file_path}
        if self.start_index is not None:
            clip_info["StartIndex"] = self.start_index
        if self.end_index is not None:
            clip_info["EndIndex"] = self.end_index
        return clip_info


@dataclass
class TimelineImportOptions:
    """Legacy dataclass for ``MediaPool.import_timeline_from_file``.

    Deprecated:
        Use :class:`pybmd.settings.ImportTimelineOptions` instead.
    """

    timeline_name: str | None = None
    import_source_clips: bool | None = None
    source_clips_path: str | None = None
    source_clips_folders: List[Folder] | List[str] | None = None
    interlace_pricessing: bool | None = None
    set_project_settings: bool | None = None

    def to_dict(self) -> dict:
        optional_keys = {
            "timelineName": self.timeline_name,
            "importSourceClips": self.import_source_clips,
            "sourceClipsPath": self.source_clips_path,
            "sourceClipsFolders": self.source_clips_folders,
            "interlaceProcessing": self.interlace_pricessing,
            "setProjectSettings": self.set_project_settings,
        }
        return {
            key: value for key, value in optional_keys.items() if value is not None
        }


# def asdict_inside_list(list: list) -> list:
#     return_list = []
#     for value in list:
#         return_list.append(asdict(value))
#     return return_list


class MediaPool(WrapperBase):
    """MediaPool Object"""

    def __init__(self, media_pool):
        super(MediaPool, self).__init__(media_pool)
        self._media_pool = self._object

    def add_sub_folder(self, folder: Folder, name: str) -> Folder:
        """add sub folder to folder

        Args:
            folder (Folder): folder to add sub folder to
            name (str): name of new sub folder

        Returns:
            Folder: folder object of new sub folder
        """
        return Folder(self._media_pool.AddSubFolder(folder._folder, name))

    @multimethod
    @requires_resolve_version(
        deprecated_in="21.1.0",
        moved_to="MediaPool.append_to_timeline([ClipInfo])",
        notes="Deprecated calling convention since DR 21.1.0. Pass a list of ClipInfo instead",
    )
    def append_to_timeline(self, clips: List["MediaPoolItem"]) -> List[TimelineItem]:
        """append clips to current timeline

        Args:
            clips (List[MediaPoolItem]|List[ClipInfo]): clips to append to current timeline

        Returns:
            List[TimelineItem]: timeline items of appended clips at timeline

        Deprecated:
            Passing a list of MediaPoolItem is a deprecated calling convention since
            DaVinci Resolve 21.1.0. Pass a list of :class:`ClipInfo` instead.
        """

        temp_list = self._media_pool.AppendToTimeline(
            [clip._media_pool_item for clip in clips]
        )
        return [TimelineItem(timeline_item) for timeline_item in temp_list]

    @multimethod
    def append_to_timeline(  # noqa: F811
        self, clip_info_list: List["ClipInfo"]
    ) -> List["TimelineItem"]:
        temp_list = self._media_pool.AppendToTimeline(
            [clip_info.to_dict() for clip_info in clip_info_list]
        )
        return [TimelineItem(timeline_item) for timeline_item in temp_list]

    def create_empty_timeline(
        self, name: str, timecode: str | None = None
    ) -> Optional[Timeline]:
        """Adds a new empty timeline with the given name.

        Args:
            name (str): timeline name
            timecode (str, optional): start timecode, e.g. ``"01:00:00:00"``.
                Only sent when provided. Defaults to None.

        Returns:
            Timeline | None: the created timeline, or None if the timeline could
                not be created (e.g. empty or conflicting name). Since DR 21.2.1 a
                conflicting name no longer opens a modal dialog.
        """
        if timecode is None:
            timeline = self._media_pool.CreateEmptyTimeline(name)
        else:
            timeline = self._media_pool.CreateEmptyTimeline(name, timecode)
        if timeline is None:
            return None
        return Timeline(timeline)

    @multimethod
    @requires_resolve_version(
        deprecated_in="21.1.0",
        moved_to="MediaPool.create_timeline_from_clips(name, [ClipInfo])",
        notes="Deprecated calling convention since DR 21.1.0. Pass a list of ClipInfo instead",
    )
    def create_timeline_from_clips(
        self, name: str, clips: List["MediaPoolItem"]
    ) -> Timeline:
        """create new timeline from clips with name

        Args:
            name (str): new timeline name
            clips (List[MediaPoolItem]): clips to create timeline from

        Returns:
            Timeline: new timeline object

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, use
            ``create_timeline_from_clips(name, [ClipInfo(...), ...])`` instead.
        """
        return Timeline(
            self._media_pool.CreateTimelineFromClips(
                name, [clip._media_pool_item for clip in clips]
            )
        )

    @multimethod
    def create_timeline_from_clips(  # noqa: F811
        self, name: str, clip_info_list: List["ClipInfo"]
    ) -> Timeline:
        """create new timeline from ClipInfo list with name

        Args:
            name (str): new timeline name
            clip_info_list (List[ClipInfo]): clip infos to create timeline from

        Returns:
            Timeline: new timeline object
        """
        return Timeline(
            self._media_pool.CreateTimelineFromClips(
                name, [clip_info.to_dict() for clip_info in clip_info_list]
            )
        )

    def delete_clip_mattes(
        self, media_pool_item: MediaPoolItem, paths: List[str]
    ) -> bool:
        """Delete mattes based on their file paths for specified media pool item

        Args:
            media_pool_item (MediaPoolItem): media pool item to delete mattes for
            paths (List[str]): matte file paths to delete

        Returns:
            bool: true if successful, false if not
        """
        return self._media_pool.DeleteClipMattes(
            media_pool_item._media_pool_item, paths
        )

    def delete_clips(self, clips: List[MediaPoolItem]) -> bool:
        """Delete clips from media pool"""
        return self._media_pool.DeleteClips([clip._media_pool_item for clip in clips])

    def delete_folders(self, subfolders: List[Folder]) -> bool:
        """delete folders from media pool"""
        return self._media_pool.DeleteFolders([folder._folder for folder in subfolders])

    def delete_timelines(self, timelines: List[Timeline]) -> bool:
        """delete timelines from media pool

        Args:
            timelines (List[Timeline]): list of timelines to delete

        Returns:
            bool: true if successful, false if not
        """
        return self._media_pool.DeleteTimelines(
            [timeline._timeline for timeline in timelines]
        )

    def export_metadata(
        self, file_name: str, clips: List[MediaPoolItem] | None = None
    ) -> bool:
        """export metadata to csv file

        Args:
            file_name (str): export metadata csv file name
            clips (List[MediaPoolItem]): clips to export metadata for If no clips are specified, all clips from media pool will be used.

        Returns:
            bool: True if successful, False if not
        """
        if not clips:
            return self._media_pool.ExportMetadata(file_name)

        return self._media_pool.ExportMetadata(
            file_name, [clip._media_pool_item for clip in clips]
        )

    def get_clip_matte_list(self, media_pool_item: MediaPoolItem) -> List[Path]:
        """get list of clip mattes for specified media pool item"""
        path_list = []
        for str_path in self._media_pool.GetClipMatteList(
            media_pool_item._media_pool_item
        ):
            path_list.append(Path(str_path))
        return path_list

    def get_current_folder(self) -> Folder:
        """get current folder

        Returns:
            Folder: current folder object
        """
        return Folder(self._media_pool.GetCurrentFolder())

    def get_root_folder(self) -> Folder:
        """return root folder object of media pool

        Returns:
            Folder: root folder object
        """
        return Folder(self._media_pool.GetRootFolder())

    def get_timeline_matte_list(self, folder: Folder) -> List[MediaPoolItem]:
        """Get mattes in specified Folder

        Args:
            folder (Folder): folder to get mattes for

        Returns:
            List[MediaPoolItem]: list of media pool items that are mattes
        """
        media_pool_item_list = []
        for media_pool_item in self._media_pool.GetTimelineMatteList(folder._folder):
            media_pool_item_list.append(MediaPoolItem(media_pool_item))
        return media_pool_item_list

    @multimethod
    @requires_resolve_version(
        deprecated_in="21.1.0",
        moved_to="MediaPool.import_media([ImportClipInfo])",
        notes="Deprecated calling convention since DR 21.1.0. Pass a list of ImportClipInfo instead",
    )
    def import_media(self, file_paths: List[str]) -> List[MediaPoolItem]:
        """Imports specified file/folder paths into current Media Pool folder.


        Args:
            file_paths (List[str]): Input is an array of file/folder paths.

        Returns:
            List[MediaPoolItem]: Returns a list of the MediaPoolItem created.

        Deprecated:
            Deprecated calling convention since DaVinci Resolve 21.1.0, use
            ``import_media([ImportClipInfo(file_path=path), ...])`` instead.
        """
        media_pool_items = self._media_pool.ImportMedia(file_paths)
        if not media_pool_items:
            return []
        return [
            MediaPoolItem(media_pool_item) for media_pool_item in media_pool_items
        ]

    @multimethod
    def import_media(  # noqa: F811
        self, clip_info_list: List["ImportClipInfo"]
    ) -> List[MediaPoolItem]:
        """Imports file path(s) into current Media Pool folder as specified in the
        ImportClipInfo list.

        Each ImportClipInfo gets imported as one MediaPoolItem unless
        'Show Individual Frames' is turned on.

        Args:
            clip_info_list (List[ImportClipInfo]): clip infos to import, e.g.
                ``[ImportClipInfo("file_%03d.dpx", 1, 100)]`` imports
                "file_[001-100].dpx".

        Returns:
            List[MediaPoolItem]: Returns a list of the MediaPoolItem created. Empty when
                DaVinci Resolve imported nothing.

        Note:
            DaVinci Resolve only accepts this calling convention for image sequences,
            i.e. entries carrying ``start_index`` / ``end_index``. Single media files
            import nothing and yield an empty list - pass their paths as strings instead.
        """
        media_pool_items = self._media_pool.ImportMedia(
            [clip_info.to_dict() for clip_info in clip_info_list]
        )
        if not media_pool_items:
            return []
        return [
            MediaPoolItem(media_pool_item) for media_pool_item in media_pool_items
        ]

    @multimethod
    def import_media(self, clip_info_list: List[dict]) -> List[MediaPoolItem]:  # noqa: F811
        """Imports file path(s) into current Media Pool folder as specified in the
        clipInfo dict list.

        Args:
            clip_info_list (List[dict]): dicts of "FilePath" (str), "StartIndex" (int)
                and "EndIndex" (int), e.g.
                ``[{"FilePath": "file_%03d.dpx", "StartIndex": 1, "EndIndex": 100}]``.

        Returns:
            List[MediaPoolItem]: Returns a list of the MediaPoolItem created. Empty when
                DaVinci Resolve imported nothing.

        Note:
            DaVinci Resolve only accepts this calling convention for image sequences,
            i.e. dicts carrying "StartIndex" / "EndIndex". Single media files import
            nothing and yield an empty list - pass their paths as strings instead.
        """
        media_pool_items = self._media_pool.ImportMedia(clip_info_list)
        if not media_pool_items:
            return []
        return [
            MediaPoolItem(media_pool_item) for media_pool_item in media_pool_items
        ]

    def import_timeline_from_file(
        self,
        file_path: str | Path,
        import_option: "ImportTimelineOptions | TimelineImportOptions | dict | None" = None,
    ) -> Optional[Timeline]:
        """Creates a timeline from a file (AAF/EDL/XML/FCPXML/DRT/ADL/OTIO).

        Args:
            file_path (str | Path): timeline file path
            import_option (ImportTimelineOptions | TimelineImportOptions | dict, optional):
                import options. Pass :class:`~pybmd.settings.ImportTimelineOptions`
                or a camelCase dict; legacy :class:`TimelineImportOptions` is still
                accepted with a deprecation warning. ``sourceClipsFolders`` entries
                that are :class:`~pybmd.folder.Folder` instances are unwrapped
                automatically. Defaults to None.

        Returns:
            Timeline | None: created timeline object, or None if import failed

        Raises:
            APIVersionError: If ``setProjectSettings`` is provided on Resolve < 21.2.1
        """
        if import_option is None:
            timeline = self._media_pool.ImportTimelineFromFile(str(file_path))
        else:
            if isinstance(import_option, TimelineImportOptions):
                warnings.warn(
                    "TimelineImportOptions is deprecated; use "
                    "pybmd.settings.ImportTimelineOptions instead",
                    APIDeprecationWarning,
                    stacklevel=2,
                )
                option_dict = import_option.to_dict()
            elif isinstance(import_option, dict):
                option_dict = dict(import_option)
            else:
                option_dict = import_option.model_dump(exclude_none=True)

            if "setProjectSettings" in option_dict:
                require_resolve_version_for_argument(
                    "MediaPool.import_timeline_from_file",
                    "setProjectSettings",
                    "21.2.1",
                )

            if (
                "sourceClipsFolders" in option_dict
                and option_dict["sourceClipsFolders"] is not None
            ):
                option_dict["sourceClipsFolders"] = [
                    folder._folder if isinstance(folder, Folder) else folder
                    for folder in option_dict["sourceClipsFolders"]
                ]

            timeline = self._media_pool.ImportTimelineFromFile(
                str(file_path), option_dict
            )

        if timeline is None:
            return None
        return Timeline(timeline)

    def move_clips(self, clips: List[MediaPoolItem], target_folder: Folder) -> bool:
        """Moves specified clips to target Folder

        Args:
            clips (List[MediaPoolItem]): list of clips to move
            target_folder (Folder): target folder to move clips to

        Returns:
            bool: true if successful, false if not
        """
        return self._media_pool.MoveClips(
            [clip._media_pool_item for clip in clips], target_folder._folder
        )

    def move_folders(self, folders: List[Folder], target_folder: Folder) -> bool:
        """move folders to target folder


        Args:
            folders (List[Folder]): folders to move
            target_folder (Folder): target folder to move folders to

        Returns:
            bool: true if successful, false if not
        """
        return self._media_pool.MoveFolders(
            [folder._folder for folder in folders], target_folder._folder
        )

    def relink_clips(
        self, media_pool_items: List[MediaPoolItem], folder_path: str
    ) -> bool:
        """Update the folder location of specified media pool clips with the specified folderpath

        Args:
            media_pool_items (List[MediaPoolItem]): clips to relink
            folder_path (str): folder path to relink clips to

        Returns:
            bool: True if successful, False if not
        """
        return self._media_pool.RelinkClips(
            [clip._media_pool_item for clip in media_pool_items], str(folder_path)
        )

    def set_current_folder(self, folder: Folder) -> bool:
        """set current folder"""
        return self._media_pool.SetCurrentFolder(folder._folder)

    def unlink_clips(self, media_pool_items: List[MediaPoolItem]) -> bool:
        """Unlink specified media pool clips"""
        return self._media_pool.UnlinkClips(
            [clip._media_pool_item for clip in media_pool_items]
        )

    ##########################################################################################################################
    # Add at DR18.0.0
    @requires_resolve_version(added_in="18.0.0")
    def refresh_folders(self) -> bool:
        """Updates the folders in collaboration mode

        Returns:
            bool: True if successful

        Raises:
            APIVersionError: If Resolve version < 18.0.0

        Version:
            Added in DaVinci Resolve 18.0.0
        """
        return self._media_pool.RefreshFolders()

    def get_unique_id(self) -> str:
        """get unique id of media pool object"""
        return self._media_pool.GetUniqueId()

    ##########################################################################################################################
    # Add at DR18.5.0 Beta

    @requires_resolve_version(added_in="18.5.0")
    def import_folder_from_file(self, file_path: str, source_clips_path: str) -> bool:
        """Returns true if import from given DRB filePath is successful, false otherwise

        Args:
            file_path (str): file path to DRB file
            source_clips_path (str): sourceClipsPath is a tring that specifies a filesystem path to search for source clips if the media is inaccessible in their original path, empty by default

        Returns:
            bool: Returns true if import from given DRB filePath is successful, false otherwise

        Raises:
            APIVersionError: If Resolve version < 18.5.0

        Version:
            Added in DaVinci Resolve 18.5.0 Beta
        """
        return self._media_pool.ImportFolderFromFile(file_path, source_clips_path)

    ##########################################################################################################################
    # Add at DR18.6.4
    @requires_resolve_version(added_in="18.6.4")
    def create_stereo_clip(
        self, left_media_pool_item: MediaPoolItem, right_media_pool_item: MediaPoolItem
    ) -> MediaPoolItem:
        """Takes in two existing media pool items and creates a new 3D stereoscopic media pool entry replacing the input media in the media pool.

        Args:
            left_media_pool_item (MediaPoolItem): left media pool item
            right_media_pool_item (MediaPoolItem): right media pool item

        Returns:
            MediaPoolItem: 3D stereoscopic media pool entry

        Raises:
            APIVersionError: If Resolve version < 18.6.4

        Version:
            Added in DaVinci Resolve 18.6.4
        """
        return MediaPoolItem(
            self._media_pool.CreateStereoClip(
                left_media_pool_item._media_pool_item,
                right_media_pool_item._media_pool_item,
            )
        )

    ##########################################################################################################################
    # Add at DR19.0.2
    @requires_resolve_version(added_in="19.0.2")
    def get_selected_clips(self) -> List[MediaPoolItem]:
        """Returns the current selected MediaPoolItems

        Returns:
            List[MediaPoolItem]: current selected MediaPoolItems

        Raises:
            APIVersionError: If Resolve version < 19.0.2

        Version:
            Added in DaVinci Resolve 19.0.2
        """
        media_pool_items = list()
        for mp_item in self._media_pool.GetSelectedClips():
            media_pool_items.append(MediaPoolItem(mp_item))
        return media_pool_items

    @requires_resolve_version(added_in="19.0.2")
    def set_selected_clip(self, media_pool_item: MediaPoolItem) -> bool:
        """Sets the selected MediaPoolItem to the given MediaPoolItem

        Args:
            media_pool_item (MediaPoolItem): selected MediaPoolItem

        Returns:
            bool: Returns true if successful, false if not
        """
        return self._media_pool.SetSelectedClip(media_pool_item._media_pool_item)

    ##########################################################################################################################
    # Add at DR19.1.0

    @requires_resolve_version(
        added_in="19.1.0", notes="Currently non-functional due to API issues"
    )
    def auto_sync_audio(
        self,
        media_pool_items: List["MediaPoolItem"],
        audio_sync_settings: "AudioSyncSetting",
    ) -> bool:
        """Syncs audio for specified [MediaPoolItems] (list). The list must contain a minimum of two MediaPoolItems - at least one video and one audio clip.
        #BUG NOT WORKING IN DR19.1.X because Resolve's API not working

        Args:
            media_pool_items (List[MediaPoolItem]): _description_
            audio_sync_settings (AudioSyncSetting): _description_

        Returns:
            bool: Returns True if successful. Refer to 'AudioSyncSetting' section for details.

        Raises:
            APIVersionError: If Resolve version < 19.1.0

        Version:
            Added in DaVinci Resolve 19.1.0
        """
        return self._media_pool.AutoSyncAudio(media_pool_items, audio_sync_settings)

    ##########################################################################################################################
    # Add at DR 21.1.0

    @requires_resolve_version(added_in="21.1.0")
    def create_multicam_clip(
        self,
        clips: List["MediaPoolItem"],
        multicam_options: "MulticamOptions | dict",
    ) -> List["MediaPoolItem"]:
        """Creates a multicam clip from the specified [MediaPoolItems] (list).

        Args:
            clips (List[MediaPoolItem]): MediaPoolItems to build the multicam clip from.
            multicam_options (MulticamOptions | dict): Multicam creation options. Refer
                to 'MulticamOptions' section for details.

        Returns:
            List[MediaPoolItem]: The created multicam clip(s). Empty list if creation failed.

        Raises:
            APIVersionError: If Resolve version < 21.1.0

        Version:
            Added in DaVinci Resolve 21.1.0
        """
        media_pool_items = [clip._media_pool_item for clip in clips]
        options_dict = (
            multicam_options
            if isinstance(multicam_options, dict)
            else multicam_options.model_dump(exclude_none=True)
        )
        multicam_clips = self._media_pool.CreateMulticamClip(
            media_pool_items, options_dict
        )
        if not multicam_clips:
            return []
        return [MediaPoolItem(multicam_clip) for multicam_clip in multicam_clips]

    ##########################################################################################################################
    # Add at DR 21.1.2

    @requires_resolve_version(added_in="21.1.2")
    def create_empty_photo_album(self, name: str) -> "PhotoAlbum":
        """Adds a new, empty photo album with the given name.

        Args:
            name (str): photo album name

        Returns:
            PhotoAlbum: the created photo album

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.photo_album import PhotoAlbum

        return PhotoAlbum(self._media_pool.CreateEmptyPhotoAlbum(name))

    @requires_resolve_version(added_in="21.1.2")
    def create_photo_album_from_photos(
        self, name: str, photos: List["MediaPoolItem"]
    ) -> "PhotoAlbum":
        """Creates a new photo album with the given name and adds the given still image
        media pool items to it.

        Args:
            name (str): photo album name
            photos (List[MediaPoolItem]): still image media pool items

        Returns:
            PhotoAlbum: the created photo album

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.photo_album import PhotoAlbum

        return PhotoAlbum(
            self._media_pool.CreatePhotoAlbumFromPhotos(
                name, [photo._media_pool_item for photo in photos]
            )
        )

    @requires_resolve_version(added_in="21.1.2")
    def delete_photo_albums(self, photo_albums: List["PhotoAlbum"]) -> bool:
        """Deletes the given photo albums from the media pool.

        Args:
            photo_albums (List[PhotoAlbum]): photo albums to delete

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        return self._media_pool.DeletePhotoAlbums(
            [photo_album._photo_album for photo_album in photo_albums]
        )

    @requires_resolve_version(added_in="21.1.2")
    def add_to_photo_album(
        self, photos: List["MediaPoolItem"]
    ) -> List["PhotoAlbumItem"]:
        """Adds the given still image media pool items to the current photo album.

        Args:
            photos (List[MediaPoolItem]): still image media pool items

        Returns:
            List[PhotoAlbumItem]: the added photos, an empty list on failure

        Raises:
            APIVersionError: If Resolve version < 21.1.2

        Version:
            Added in DaVinci Resolve 21.1.2
        """
        from pybmd.photo_album_item import PhotoAlbumItem

        added_items = self._media_pool.AddToPhotoAlbum(
            [photo._media_pool_item for photo in photos]
        )
        return [PhotoAlbumItem(item) for item in added_items or []]
