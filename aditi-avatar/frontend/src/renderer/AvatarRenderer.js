import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

/**
 * AvatarRenderer Pipeline.
 * 
 * NOTE: High-fidelity Aditi models, custom shaders, and proprietary 
 * expression maps are not included in this release.
 */
export class AvatarRenderer {
    constructor(canvasElement) {
        this.canvas = canvasElement;
        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
        this.renderer = new THREE.WebGLRenderer({
            canvas: this.canvas,
            alpha: true,
            antialias: true
        });
        
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(window.devicePixelRatio);
        this.renderer.outputEncoding = THREE.sRGBEncoding;

        this.avatar = null;
        this.mixer = null;
        this.clock = new THREE.Clock();
        
        // Morph target dictionary for quick access during lip sync
        this.morphTargetDictionary = {};
        this.morphTargetInfluences = [];

        this._initLighting();
    }

    _initLighting() {
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        this.scene.add(ambientLight);

        const dirLight = new THREE.DirectionalLight(0xffffff, 1.2);
        dirLight.position.set(2, 5, 5);
        this.scene.add(dirLight);
    }

    async loadAvatar(url) {
        return new Promise((resolve, reject) => {
            console.log(`[AvatarRenderer] Loading avatar from ${url}`);
            const loader = new GLTFLoader();
            loader.load(
                url,
                (gltf) => {
                    this.avatar = gltf.scene;
                    this.scene.add(this.avatar);

                    // Setup animation mixer for idle animations
                    this.mixer = new THREE.AnimationMixer(this.avatar);
                    if (gltf.animations.length > 0) {
                        this.mixer.clipAction(gltf.animations[0]).play();
                    }

                    // Map morph targets (blend shapes) for lip sync
                    this.avatar.traverse((child) => {
                        if (child.isMesh && child.morphTargetDictionary) {
                            this.morphTargetDictionary = child.morphTargetDictionary;
                            this.morphTargetInfluences = child.morphTargetInfluences;
                        }
                    });

                    // Position camera to frame the face/upper body
                    const box = new THREE.Box3().setFromObject(this.avatar);
                    const center = box.getCenter(new THREE.Vector3());
                    this.camera.position.set(center.x, center.y + 0.1, center.z + 1.5);
                    this.camera.lookAt(center);

                    console.log("[AvatarRenderer] Avatar loaded and initialized.");
                    resolve();
                },
                (xhr) => {
                    console.log(`[AvatarRenderer] ${(xhr.loaded / xhr.total * 100)}% loaded`);
                },
                (error) => {
                    console.error("[AvatarRenderer] Error loading avatar:", error);
                    reject(error);
                }
            );
        });
    }

    updateBlendShapes(weights) {
        if (!this.morphTargetInfluences) return;

        // Apply weights from the backend lip-sync engine
        for (const [shapeName, weight] of Object.entries(weights)) {
            const index = this.morphTargetDictionary[shapeName];
            if (index !== undefined) {
                // Smooth interpolation could be added here, 
                // but the backend sends high-fps data
                this.morphTargetInfluences[index] = weight;
            }
        }
    }

    render() {
        requestAnimationFrame(() => this.render());
        const delta = this.clock.getDelta();

        if (this.mixer) {
            this.mixer.update(delta);
        }

        this.renderer.render(this.scene, this.camera);
    }
}
