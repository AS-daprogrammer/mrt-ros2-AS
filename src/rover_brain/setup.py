from setuptools import find_packages, setup

package_name = 'rover_brain'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='archit',
    maintainer_email='architsingh.blr@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
          'health_node = rover_brain.doublenode:main_health',
          'mode_server = rover_brain.doublenode:main_mode',
          'counterpub = rover_brain.counterpubsub:counterpub',
          'countersub = rover_brain.counterpubsub:countersub',
          'waypoint_driver = rover_brain.waypointdriver:main'
        ],
    },
)
