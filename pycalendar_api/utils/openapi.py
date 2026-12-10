from pathlib import Path


def build_urls_from_openapi_schema(openapi_path: Path|str, fpath: Path|str, *, strip_base_api: bool=True) -> Path:
    """Extract the route paths of a downloaded `openapi.json` schema and export them to a text file

    Args:
        openapi_path (Path | str): Path of the openapi schema
        fpath (Path | str): Path of the text file
        strip_base_api (bool, optional): Strip the base path of the API (`/api/v1`)

    Returns:
        Path: Absolute path of the exported file
    """
    import json

    from pycalendar_api.config import CONSTANTS

    openapi_path = Path(openapi_path).absolute()
    fpath = Path(fpath).absolute()
    with open(openapi_path, encoding=CONSTANTS.ENCODING) as oa_fd:
        schema = json.load(oa_fd)
        with open(fpath, 'w', encoding=CONSTANTS.ENCODING) as url_fd:
            # Endpoints is in schema['paths'].keys()
            if strip_base_api:
                # strip api base_url
                stripped_paths = (x.lstrip(CONSTANTS.API_ENDPOINT) for x in schema['paths'])
                url_fd.writelines("\n".join(stripped_paths))
            else:
                url_fd.writelines("\n".join(schema['paths'].keys()))

    print(f"URLs extracted from the openapi schema {openapi_path} to -> {fpath}")
    return fpath
