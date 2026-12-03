import yaml


def read_config(path: str = "./config/config.yaml") -> dict:
  with open(path) as stream:
    try:
      config = yaml.safe_load(stream)
    except yaml.YAMLError as e:
      raise RuntimeError(f"Error while reading config file: {e}") from e
    return config
