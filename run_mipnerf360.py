# =============================================================================
#  Imports
# =============================================================================

import os

from run_single import run_single
from gs2mesh_utils.argument_utils import ArgParser, encode_string

# =============================================================================
#  Run
# =============================================================================

DEFAULT_KITCHEN_SCENE_ROOT = os.environ.get("GS2MESH_KITCHEN_SCENE_ROOT", "/root/autodl-tmp/kitchen")
DEFAULT_KITCHEN_GS_MODEL = os.environ.get(
    "GS2MESH_KITCHEN_GS_MODEL",
    os.path.join(DEFAULT_KITCHEN_SCENE_ROOT, "_hrgsrefiner_assets", "kitchen_mip_vanilla_images8_v1", "mip30k"),
)
DEFAULT_KITCHEN_IMAGES_DIR = os.environ.get("GS2MESH_KITCHEN_IMAGES_DIR", "images_8")


def apply_kitchen_mipsplatting_defaults(args):
    if list(getattr(args, "scans", [])) == ["counter", "garden"]:
        args.scans = ["kitchen"]
    if getattr(args, "colmap_dir_override", None) is None:
        args.colmap_dir_override = DEFAULT_KITCHEN_SCENE_ROOT
    if getattr(args, "GS_model_path_override", None) is None:
        args.GS_model_path_override = DEFAULT_KITCHEN_GS_MODEL
    if getattr(args, "images_dir_name", "images") == "images":
        args.images_dir_name = DEFAULT_KITCHEN_IMAGES_DIR
    if getattr(args, "experiment_folder_name", None) is None:
        args.experiment_folder_name = "MipNerf360_kitchen_mipsplatting30k"
    args.skip_video_extraction = True
    args.skip_colmap = True
    args.skip_GS = True
    args.downsample = 1
    return args


def validate_external_inputs(args):
    if getattr(args, "colmap_dir_override", None) is not None and not os.path.isdir(args.colmap_dir_override):
        raise FileNotFoundError(f"Scene root not found: {args.colmap_dir_override}")
    if getattr(args, "GS_model_path_override", None) is not None and not os.path.isdir(args.GS_model_path_override):
        raise FileNotFoundError(f"External GS model path not found: {args.GS_model_path_override}")
    if getattr(args, "GS_model_path_override", None):
        point_cloud = os.path.join(
            args.GS_model_path_override,
            "point_cloud",
            f"iteration_{int(args.GS_iterations)}",
            "point_cloud.ply",
        )
        if not os.path.isfile(point_cloud):
            raise FileNotFoundError(
                f"Expected point cloud missing for GS iteration {int(args.GS_iterations)}: {point_cloud}"
            )

def run_mipnerf360(args):
    
    # =============================================================================
    #  Create meshes and evaluate
    # =============================================================================

    for scan_name in args.scans:

        # =============================================================================
        #  Create mesh
        # =============================================================================

        args.colmap_name = scan_name
        args.GS_port = GS_port_orig + encode_string(scan_name)
        print(args.colmap_name)
        print(args)
        ply_file = run_single(args)

# =============================================================================
#  Main driver code with arguments
# =============================================================================

if __name__ == "__main__":
    parser = ArgParser('MipNerf360')
    parser.parser.add_argument(
        '--colmap_dir_override',
        type=str,
        default=None,
        help='Optional scene root override. Expected to contain sparse/0 and the image folder.',
    )
    parser.parser.add_argument(
        '--images_dir_name',
        type=str,
        default='images',
        help='Image folder name used by the external GS scene loader. For kitchen mip30k this is usually images_8.',
    )
    parser.parser.add_argument(
        '--GS_model_path_override',
        type=str,
        default=None,
        help='Optional external GS model directory override. Expected to contain point_cloud/iteration_<GS_iterations>/point_cloud.ply.',
    )
    parser.parser.add_argument(
        '--disable_kitchen_mipsplatting_defaults',
        action='store_true',
        help='Disable the kitchen+mip30k default entrypoint and fall back to the repository\'s generic MipNeRF360 behavior.',
    )
    args = parser.parse_args()
    if not args.disable_kitchen_mipsplatting_defaults:
        args = apply_kitchen_mipsplatting_defaults(args)
    validate_external_inputs(args)
    if args.downsample > 1 and getattr(args, "colmap_dir_override", None) is None:
        args.skip_colmap = False
    GS_port_orig = args.GS_port
    run_mipnerf360(args)
