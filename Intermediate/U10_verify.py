import traceback

import unreal

unreal.EditorPythonScripting.set_keep_python_script_alive(True)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
worlds = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assets = unreal.EditorAssetLibrary
editors = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
for name in ('MyPlayer10', 'UI_Final', 'UI_Base10'):
    item = assets.load_asset(f'/Game/U10/{name}')
    if item:
        editors.close_all_editors_for_asset(item)
if not levels.load_level('/Game/U10/LevelU10-01'):
    raise RuntimeError('Cannot open the saved U10 level')

levels.editor_request_begin_play()
seen = set()
first_world = None
elapsed = 0.0


def check(delta):
    global first_world, elapsed
    elapsed += delta
    if elapsed > 100:
        unreal.unregister_slate_post_tick_callback(handle)
        return
    try:
        world = worlds.get_game_world()
        pawn = unreal.GameplayStatics.get_player_character(world, 0) if world else None
        if not pawn or 'MyPlayer10' not in pawn.get_class().get_name():
            return
        path = world.get_path_name()
        hp = pawn.get_editor_property('HP')
        if first_world is None:
            first_world = path
        if (path, hp) not in seen:
            seen.add((path, hp))
            unreal.log(f'U10 CLEAN PLAYTEST World={path} HP={hp}')
        if 'UEDPIE_1' in path or (path != first_world and hp == 1.0):
            unreal.log('U10 CLEAN PLAYTEST restart restored the player to full health.')
            unreal.unregister_slate_post_tick_callback(handle)
    except Exception:
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.log_error(traceback.format_exc())


handle = unreal.register_slate_post_tick_callback(check)
