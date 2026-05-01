def iter_leaf_paths(tree, prefix=None):
    if prefix is None:
        prefix = []
    for key, value in tree.items():
        if isinstance(value, dict) and "path" not in value:
            yield from iter_leaf_paths(value, prefix + [key])
            continue
        yield prefix + [key], value
