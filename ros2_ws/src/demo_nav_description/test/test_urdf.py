"""Both robot models expand with xacro and have the frames, joints and plugins navigation needs."""
import os
import subprocess
import xml.etree.ElementTree as ET

import pytest

URDF = os.path.join(os.path.dirname(__file__), '..', 'urdf')
LIDAR = {'tb3': 'base_scan', 'tb4': 'rplidar_link'}


def expand(robot):
    path = os.path.join(URDF, f'{robot}.urdf.xacro')
    return ET.fromstring(subprocess.check_output(['xacro', path]))


@pytest.mark.parametrize('robot', ['tb3', 'tb4'])
def test_model(robot):
    urdf = expand(robot)
    assert urdf.get('name') == robot
    joints = {j.get('name'): j.get('type') for j in urdf.findall('joint')}
    assert joints['wheel_left_joint'] == joints['wheel_right_joint'] == 'continuous'
    links = {link.get('name') for link in urdf.findall('link')}
    assert {'base_footprint', 'base_link', 'imu_link', LIDAR[robot]} <= links
    plugins = {p.get('name') for p in urdf.iter('plugin')}
    assert 'gz::sim::systems::DiffDrive' in plugins
    frames = {s.find('gz_frame_id').text for s in urdf.iter('sensor')}
    assert frames == {LIDAR[robot], 'imu_link'}


@pytest.mark.parametrize('robot', ['tb3', 'tb4'])
def test_wheels_touch_the_floor(robot):
    """Wheel axle height above base_footprint equals the wheel radius."""
    urdf = expand(robot)
    base_z = float(urdf.find("joint[@name='base_joint']/origin").get('xyz').split()[2])
    for side in ('left', 'right'):
        z = float(urdf.find(f"joint[@name='wheel_{side}_joint']/origin").get('xyz').split()[2])
        radius = float(urdf.find(f"link[@name='wheel_{side}_link']/collision/geometry/sphere")
                       .get('radius'))
        assert abs(base_z + z - radius) < 1e-6
