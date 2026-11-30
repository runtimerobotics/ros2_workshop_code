"""Every launch file of the three nav packages builds, and every file it points at exists."""
import glob
import importlib.util
import os

from ament_index_python.packages import get_package_share_directory
import pytest
import yaml

PACKAGES = ['demo_nav_description', 'demo_nav_gazebo', 'demo_nav']
LAUNCH = [f for p in PACKAGES
          for f in glob.glob(
              os.path.join(get_package_share_directory(p), 'launch', '*.launch.py'))]
NAV = get_package_share_directory('demo_nav')
GAZEBO = get_package_share_directory('demo_nav_gazebo')


def test_found_launch_files():
    assert len(LAUNCH) == 5


@pytest.mark.parametrize('path', LAUNCH, ids=os.path.basename)
def test_launch_description(path):
    spec = importlib.util.spec_from_file_location('launch_file', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.generate_launch_description().entities


@pytest.mark.parametrize('robot', ['tb3', 'tb4'])
def test_params(robot):
    nav2 = yaml.safe_load(open(os.path.join(NAV, 'config', f'nav2_{robot}.yaml')))
    slam = yaml.safe_load(open(os.path.join(NAV, 'config', f'slam_{robot}.yaml')))
    # the bridge carries TwistStamped, so every node that sends or reads cmd_vel must use it
    for node in ['controller_server', 'velocity_smoother', 'collision_monitor',
                 'behavior_server', 'docking_server']:
        assert nav2[node]['ros__parameters']['enable_stamped_cmd_vel'] is True, node
    assert slam['slam_toolbox']['ros__parameters']['base_frame'] == 'base_footprint'


@pytest.mark.parametrize('world', ['house', 'warehouse'])
def test_world_and_map(world):
    assert os.path.isfile(os.path.join(GAZEBO, 'worlds', f'{world}.sdf'))
    meta = yaml.safe_load(open(os.path.join(NAV, 'maps', f'{world}.yaml')))
    assert os.path.isfile(os.path.join(NAV, 'maps', meta['image']))
    assert meta['resolution'] == 0.05
