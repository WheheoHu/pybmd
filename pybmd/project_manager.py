from pybmd.decorators import minimum_resolve_version, requires_resolve_version
from pathlib import Path
from pybmd._wrapper_base import WrapperBase
from pybmd.project import Project
from typing import TYPE_CHECKING, Dict, List


if TYPE_CHECKING:
    from pybmd.settings import (
        CloudProjectsSetting,
        ProjectAttributes,
        ProjectLibraryInfo,
    )

DatabaseList = List[Dict]


class ProjectManager(WrapperBase):
    def __init__(self, project_manager):
        super(ProjectManager, self).__init__(project_manager)
        self._project_manager = self._object

    def close_project(self, project: Project) -> bool:
        """close project

        Args:
            project (Project): project to close

        Returns:
            bool: true if project was closed, false otherwise
        """
        return self._project_manager.CloseProject(project.get_self_project())

    def create_folder(self, folder_name: str) -> bool:
        """Creates a folder if folderName(string) is unique.

        Args:
            folder_name (str): folder name to create

        Returns:
            bool: True if folder was created, False otherwise
        """
        return self._project_manager.CreateFolder(folder_name)

    def create_project(
        self, project_name: str, media_location_path: str | None = None
    ) -> Project:
        """Creates and returns a project if projectName(string) is unique, and None if it is not.

        Args:
            project_name (str): Project name to create
            media_location_path (str, optional): Optional media location path for the project. Defaults to None.

        Returns:
            Project: created project object
        """
        if media_location_path is not None:
            return Project(
                project=self._project_manager.CreateProject(
                    project_name, media_location_path
                )
            )
        return Project(project=self._project_manager.CreateProject(project_name))

    def delete_folder(self, folder_name: str) -> bool:
        """Deletes the specified folder if it exists

        Args:
            folder_name (str): Folder name to delete

        Returns:
            bool: True if folder was deleted, False otherwise
        """
        return self._project_manager.DeleteFolder(folder_name)

    def delete_project(self, project_name: str) -> bool:
        """Delete project in the current folder if not currently loaded"""
        return self._project_manager.DeleteProject(project_name)

    def export_project(
        self, project_name: str, file_path: Path, with_stills_and_luts: bool = True
    ) -> bool:
        """Exports project to provided file path

        Args:
            project_name (str): project to export
            file_path (path): file path to export to
            with_stills_and_luts (bool, optional): export project with still and luts. Defaults to True.

        Returns:
            bool: True if project was exported, False otherwise
        """
        return self._project_manager.ExportProject(
            project_name, str(file_path), with_stills_and_luts
        )

    @requires_resolve_version(
        deprecated_in="21.2.1",
        moved_to="ProjectManager.get_current_project_library",
        notes="Use get_current_project_library() instead",
    )
    def get_current_database(self) -> dict:
        """Returns a dictionary (with keys DbType, DbName and optional IpAddress) corresponding to the current database connection

        Returns:
            dict: database infomation with keys DbType, DbName and optional IpAddress

        Deprecated:
            Deprecated since DaVinci Resolve 21.2.1, use
            :meth:`get_current_project_library` instead.
        """
        return self._project_manager.GetCurrentDatabase()

    def get_current_project(self) -> Project:
        """Returns the current project"""
        return Project(project=self._project_manager.GetCurrentProject())

    @requires_resolve_version(
        deprecated_in="21.2.1",
        moved_to="ProjectManager.get_project_library_list",
        notes="Use get_project_library_list() instead",
    )
    def get_database_list(self) -> DatabaseList:
        """return database list

        Deprecated:
            Deprecated since DaVinci Resolve 21.2.1, use
            :meth:`get_project_library_list` instead.
        """
        return self._project_manager.GetDatabaseList()

    def get_folder_list_in_current_folder(self) -> List[str]:
        """Returns a list of folder names in current folder."""
        return self._project_manager.GetFolderListInCurrentFolder()

    def get_project_list_in_current_folder(self) -> List[str]:
        """Returns a list of project names in current folder."""
        return self._project_manager.GetProjectListInCurrentFolder()

    def goto_parent_folder(self) -> bool:
        """Opens parent folder of current folder in database if current folder has parent."""
        return self._project_manager.GotoParentFolder()

    def goto_root_folder(self) -> bool:
        """Opens root folder in database."""
        return self._project_manager.GotoRootFolder()

    def get_current_folder(self) -> str:
        """Returns the name of the current project folder, an empty string at the root."""
        return self._project_manager.GetCurrentFolder()

    # Modified at DR18.0.0
    def import_project(self, file_path: Path, project_name: str) -> bool:
        """Imports a project from the file path provided with given project name. Returns True if successful."""
        return self._project_manager.ImportProject(str(file_path), project_name)

    def load_project(self, project_name) -> "Project":
        """Loads and returns the@Project  with name = project_name (string) if there is a match found, and None if there is no matching Project."""
        return Project(project=self._project_manager.LoadProject(project_name))

    def open_folder(self, folder_name: str) -> bool:
        """Opens folder under given name."""
        return self._project_manager.OpenFolder(folder_name)

    # Modified at DR18.0.0
    def restore_project(self, file_path: Path, project_name: str) -> bool:
        """Restores a project from the file path provided with given project name. Returns True if successful."""
        return self._project_manager.RestoreProject(str(file_path), project_name)

    def save_project(self) -> bool:
        """Saves the currently loaded project with its own name. Returns True if successful."""
        return self._project_manager.SaveProject()

    @requires_resolve_version(
        deprecated_in="21.2.1",
        moved_to="ProjectManager.set_current_project_library",
        notes="Use set_current_project_library() instead",
    )
    def set_current_database(self, database_info: dict) -> bool:
        """Switches current database connection to the database specified by the keys below, and closes any open project.

        Args:
            database_info (dict): DbType: 'Disk' or 'PostgreSQL' (string) DbName: database name (string) IpAddress: IP address of the PostgreSQL server (string, optional key - defaults to '127.0.0.1')

        Returns:
            bool: True if database was set, False otherwise

        Deprecated:
            Deprecated since DaVinci Resolve 21.2.1, use
            :meth:`set_current_project_library` instead.
        """
        return self._project_manager.SetCurrentDatabase(database_info)

    ##########################################################################################################################
    # Add at DR18.0.0
    @minimum_resolve_version("18.0.0")
    def archive_project(
        self,
        project_name,
        file_path,
        is_archive_src_media: bool = True,
        is_archive_render_cache: bool = True,
        is_archive_proxy_media: bool = False,
    ) -> bool:
        """Archives project to provided filePath with the configuration as provided by the optional arguments

        Args:
            project_name (str): project to archive
            file_path (path): file path to archive to
            is_archive_src_media (bool, optional): archive project with source media. Defaults to True.
            is_archive_render_cache (bool, optional): archive project with render cache. Defaults to True.
            is_archive_proxy_media (bool, optional): archive project with proxy media. Defaults to False.

        Returns:
            bool: Returns true if archive project is successful; false otherwise

        """
        return self._project_manager.ArchiveProject(
            project_name,
            file_path,
            is_archive_src_media,
            is_archive_render_cache,
            is_archive_proxy_media,
        )

    ##############################################################################################################################
    # Add at DR18.6.4
    @minimum_resolve_version("18.6.4")
    def create_cloud_project(self, cloud_setting: "CloudProjectsSetting") -> Project:
        """Creates and returns a cloud project.

        Args:
            cloud_setting (CloudProjectsSetting):  settings for the cloud project

        Returns:
            Project: returns a cloud project
        """
        return Project(
            self._project_manager.CreateCloudProject(cloud_setting.model_dump())
        )

    @minimum_resolve_version("18.6.4")
    def import_cloud_project(
        self, file_path: str, cloud_setting: "CloudProjectsSetting"
    ) -> bool:
        """

        Args:
            file_path (str): filePath of file to import
            cloud_setting (CloudProjectsSetting): setting for the cloud project

        Returns:
            bool: Returns True if import cloud project is successful; False otherwise
        """
        return self._project_manager.ImportCloudProject(
            file_path, cloud_setting.model_dump()
        )

    @minimum_resolve_version("18.6.4")
    def restore_cloud_project(
        self, folder_path: str, cloud_setting: "CloudProjectsSetting"
    ) -> bool:
        """

        Args:
            folder_path (str): path of folder to restore
            cloud_setting (CloudProjectsSetting): setting for the cloud project

        Returns:
            bool: Returns True if restore cloud project is successful; False otherwise
        """
        return self._project_manager.RestoreCloudProject(
            folder_path, cloud_setting.model_dump()
        )

    ##############################################################################################################################
    # #Add at DR19.1.0
    @minimum_resolve_version("19.1.0")
    def load_cloud_project(self, cloud_setting: "CloudProjectsSetting") -> Project:
        """Loads and returns a cloud project with the following cloud settings if there is a match found, and None if there is no matching cloud project

        Args:
            cloud_setting (CloudProjectsSetting): cloud project settings

        Returns:
            Project: returns a cloud project
        """
        return Project(
            self._project_manager.LoadCloudProject(cloud_setting.model_dump())
        )

    ##############################################################################################################################
    # Add at DR 21.0.3
    @minimum_resolve_version("21.0.3")
    def get_project_attributes_in_current_folder(
        self,
    ) -> Dict[str, "ProjectAttributes"]:
        """Returns the attributes of every project in the current folder.

        Companion to :meth:`get_project_list_in_current_folder`, which only returns the
        project names.

        Returns:
            Dict[str, ProjectAttributes]: project name -> its attributes
                (``lastModifiedDate``, ``creationDate``, ``notes``,
                ``liveCollaborationMode``)

        Raises:
            APIVersionError: If Resolve version < 21.0.3

        Version:
            Added in DaVinci Resolve 21.0.3
        """
        from pybmd.settings import ProjectAttributes

        return {
            project_name: ProjectAttributes(**attributes)
            for project_name, attributes in (
                self._project_manager.GetProjectAttributesInCurrentFolder().items()
            )
        }

    ##############################################################################################################################
    # An API in the DR 21.1.2 API reference that pybmd had not wrapped. The changelog does
    # not say which version introduced it, so it carries no version check.

    def get_project_last_modified_time(self, project_name: str) -> int:
        """Returns the last modified time of the given project.

        Args:
            project_name (str): name of a project in the current folder

        Returns:
            int: last modified time as an epoch timestamp
        """
        return self._project_manager.GetProjectLastModifiedTime(project_name)

    ##############################################################################################################################
    # Add at DR 21.2.1

    @requires_resolve_version(added_in="21.2.1")
    def get_current_project_library(self) -> "ProjectLibraryInfo | dict":
        """Returns the current project library connection.

        Replaces the deprecated :meth:`get_current_database`.

        Returns:
            ProjectLibraryInfo | dict: current project library info
                (``ProjectLibraryType``, ``ProjectLibraryName`` and optional
                ``IpAddress``), or an empty dict if nothing was returned

        Raises:
            APIVersionError: If Resolve version < 21.2.1

        Version:
            Added in DaVinci Resolve 21.2.1
        """
        from pybmd.settings import ProjectLibraryInfo

        info = self._project_manager.GetCurrentProjectLibrary()
        if not info:
            return {}
        return ProjectLibraryInfo(**info)

    @requires_resolve_version(added_in="21.2.1")
    def get_project_library_list(self) -> List["ProjectLibraryInfo"]:
        """Returns all project libraries added to DaVinci Resolve.

        Replaces the deprecated :meth:`get_database_list`.

        Returns:
            List[ProjectLibraryInfo]: all configured local, network and cloud
                project libraries

        Raises:
            APIVersionError: If Resolve version < 21.2.1

        Version:
            Added in DaVinci Resolve 21.2.1
        """
        from pybmd.settings import ProjectLibraryInfo

        libraries = self._project_manager.GetProjectLibraryList() or []
        return [ProjectLibraryInfo(**lib) for lib in libraries]

    @requires_resolve_version(added_in="21.2.1")
    def set_current_project_library(
        self, project_library_info: "ProjectLibraryInfo | dict"
    ) -> bool:
        """Switches the current project library connection and closes any open project.

        Replaces the deprecated :meth:`set_current_database`.

        Args:
            project_library_info (ProjectLibraryInfo | dict): target library with
                ``ProjectLibraryType`` (``"Local"``, ``"Network"`` or ``"Cloud"``),
                ``ProjectLibraryName`` and optional ``IpAddress``

        Returns:
            bool: True if successful, False otherwise

        Raises:
            APIVersionError: If Resolve version < 21.2.1

        Version:
            Added in DaVinci Resolve 21.2.1
        """
        if not isinstance(project_library_info, dict):
            project_library_info = project_library_info.model_dump(exclude_none=True)
        return self._project_manager.SetCurrentProjectLibrary(project_library_info)

    # More function BELOW!

    def database_info(self, _DbType, _DbName, _IpAddress="127.0.0.1") -> dict:
        """database_info(DbType, DbName, IpAddress) generated for the database connection"""
        return dict(DbType=_DbType, DbName=_DbName, IpAddress=_IpAddress)

    def save_and_close_current_project(self) -> bool:
        """Saves the current project and closes it"""
        self.save_project()
        return self.close_project(self.get_current_project())
