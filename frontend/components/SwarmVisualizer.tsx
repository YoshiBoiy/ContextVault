'use client';

import { Canvas, useFrame } from '@react-three/fiber';
import {
    OrbitControls,
    Sphere,
    MeshDistortMaterial,
    Float,
    MeshWobbleMaterial,
    Stars,
    Line
} from '@react-three/drei';
import { Bloom, EffectComposer, Noise } from '@react-three/postprocessing';
import { useState, useRef, useMemo, useEffect } from 'react';
import * as THREE from 'three';
import { Zap, Terminal, Activity, Database, Shield } from 'lucide-react';

function Connection({ start, end, isPulsing }: { start: [number, number, number], end: [number, number, number], isPulsing: boolean }) {
    const lineRef = useRef<any>(null);

    useFrame((state) => {
        if (lineRef.current) {
            lineRef.current.material.dashOffset -= 0.01;
            lineRef.current.material.opacity = isPulsing ? 0.8 : 0.2;
        }
    });

    return (
        <Line
            ref={lineRef}
            points={[start, end]}
            color={isPulsing ? "#ff3333" : "#4444ff"}
            lineWidth={1}
            dashed
            dashScale={5}
            dashSize={0.2}
            transparent
        />
    );
}

function Agent({ position, color, speed, isPulsing }: { position: [number, number, number], color: string, speed: number, isPulsing: boolean }) {
    const mesh = useRef<THREE.Mesh>(null!);
    const [hovered, setHover] = useState(false);

    useFrame((state) => {
        const time = state.clock.getElapsedTime() * speed;
        mesh.current.position.y = position[1] + Math.sin(time) * 0.5;
        mesh.current.position.x = position[0] + Math.cos(time) * 0.2;
        mesh.current.rotation.x += 0.01;
        mesh.current.rotation.y += 0.01;
    });

    return (
        <group>
            <Connection start={[0, 0, 0]} end={position} isPulsing={isPulsing} />
            <Float speed={2} rotationIntensity={1} floatIntensity={1}>
                <mesh
                    position={position}
                    ref={mesh}
                    onPointerOver={() => setHover(true)}
                    onPointerOut={() => setHover(false)}
                    scale={hovered ? 1.2 : 1}
                >
                    <octahedronGeometry args={[0.4, 0]} />
                    <meshStandardMaterial
                        color={hovered ? 'white' : color}
                        emissive={color}
                        emissiveIntensity={isPulsing ? 10 : 2}
                        metalness={0.8}
                        roughness={0.2}
                    />
                </mesh>
            </Float>
        </group>
    );
}

function ContextNode({ isPulsing }: { isPulsing: boolean }) {
    return (
        <group>
            {/* Outer Glow */}
            <Sphere args={[1.2, 32, 32]}>
                <meshBasicMaterial color={isPulsing ? "#ff0000" : "#0000ff"} transparent opacity={0.1} />
            </Sphere>

            {/* Core */}
            <Sphere args={[0.8, 64, 64]}>
                <MeshDistortMaterial
                    color={isPulsing ? "#ff3333" : "#4444ff"}
                    speed={isPulsing ? 5 : 2}
                    distort={isPulsing ? 0.6 : 0.3}
                    radius={1}
                    emissive={isPulsing ? "#ff0000" : "#000055"}
                    emissiveIntensity={isPulsing ? 15 : 2}
                />
            </Sphere>

            {/* Inner Pulse */}
            <Sphere args={[0.4, 32, 32]}>
                <MeshWobbleMaterial
                    color="white"
                    factor={isPulsing ? 1 : 0.2}
                    speed={isPulsing ? 10 : 1}
                    emissive="white"
                    emissiveIntensity={isPulsing ? 20 : 5}
                />
            </Sphere>
        </group>
    );
}

export default function SwarmVisualizer() {
    const [isPulsing, setIsPulsing] = useState(false);
    const [isMounted, setIsMounted] = useState(false);
    const [logs, setLogs] = useState<{ msg: string, type: string, id: string, time: string }[]>([]);

    const agents = useMemo(() => [
        { id: 1, pos: [-5, 3, 0] as [number, number, number], color: '#ff00ff', speed: 1.2 },
        { id: 2, pos: [5, -3, 2] as [number, number, number], color: '#00ffff', speed: 0.8 },
        { id: 3, pos: [2, 5, -3] as [number, number, number], color: '#00ff00', speed: 1.5 },
        { id: 4, pos: [-3, -5, 1] as [number, number, number], color: '#ffff00', speed: 1.1 },
        { id: 5, pos: [6, 4, -1] as [number, number, number], color: '#ff8800', speed: 0.9 },
    ], []);

    useEffect(() => {
        setIsMounted(true);
        const now = new Date().toLocaleTimeString('en-US', { hour12: false });
        setLogs([
            { msg: "SYSTEM: CONTEXT VAULT INITIALIZED", type: "system", id: "0", time: now },
            { msg: "ATLAS: CHANGE STREAM ACTIVE (context_items.v1)", type: "atlas", id: "1", time: now },
            { msg: "SWARM: AGENT ALPHA-1 CONNECTED", type: "agent", id: "2", time: now },
        ]);

        // Attempt to connect to local WebSocket
        const connect = () => {
            try {
                // WebSocket URL - use environment variable or construct from API URL
                let wsUrl = process.env.NEXT_PUBLIC_WS_URL;
                
                if (!wsUrl && process.env.NEXT_PUBLIC_API_URL) {
                    // Construct WebSocket URL from API URL
                    try {
                        const apiUrl = new URL(process.env.NEXT_PUBLIC_API_URL);
                        const protocol = apiUrl.protocol === 'https:' ? 'wss:' : 'ws:';
                        wsUrl = `${protocol}//${apiUrl.host}/ws/swarm`;
                    } catch (e) {
                        // Fallback if URL parsing fails
                        console.warn('Failed to parse API URL, using fallback:', e);
                        const apiUrl = process.env.NEXT_PUBLIC_API_URL;
                        wsUrl = apiUrl.replace(/^https?:\/\//, 'ws://').replace('/api', '') + '/ws/swarm';
                    }
                }
                
                if (!wsUrl) {
                    console.error('WebSocket URL not configured. Set NEXT_PUBLIC_WS_URL or NEXT_PUBLIC_API_URL in .env.local');
                    return;
                }
                
                const ws = new WebSocket(wsUrl);
                ws.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    if (data.type === 'CONTEXT_ITEM_UPDATE') {
                        setIsPulsing(true);
                        setTimeout(() => setIsPulsing(false), 3000);

                        const now = new Date().toLocaleTimeString('en-US', { hour12: false });
                        setLogs(prev => [
                            ...prev.slice(-10),
                            { msg: `CONTEXT UPDATE: ${data.data._id || 'Unknown'}`, type: "event", id: Date.now().toString(), time: now },
                            { msg: `UPDATING CONTEXT AWARENESS...`, type: "push", id: (Date.now() + 1).toString(), time: now }
                        ]);
                    }
                };
                ws.onopen = () => console.log('WebSocket Connected');
                ws.onclose = () => setTimeout(connect, 2000); // Reconnect logic
            } catch (e) {
                setTimeout(connect, 2000);
            }
        };
        connect();
    }, []);

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* 3D Visualizer - 2/3 width */}
            <div className="lg:col-span-2 h-[600px] bg-[#020202] rounded-2xl overflow-hidden border border-white/5 relative group">
                <div className="absolute top-6 left-6 z-10 flex flex-col gap-1 pointer-events-none">
                    <div className="flex items-center gap-2 text-[10px] font-bold tracking-[0.2em] text-blue-500/80 uppercase">
                        <Activity size={12} className="animate-pulse" /> Live Neural State
                    </div>
                    <h2 className="text-2xl font-black text-white/90 tracking-tighter">SWARM_VIEWER_01</h2>
                </div>

                <div className="absolute bottom-6 left-6 z-10 text-[9px] font-mono text-white/30 space-y-1 pointer-events-none">
                    <p>COORDS: 40.7128° N, 74.0060° W</p>
                    <p>LATENCY: 0.24ms</p>
                    <p>THROUGHPUT: 1.2GB/s</p>
                </div>

                <Canvas camera={{ position: [0, 0, 15], fov: 45 }}>
                    <color attach="background" args={['#020202']} />
                    <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
                    <ambientLight intensity={0.2} />
                    <pointLight position={[10, 10, 10]} intensity={1} />

                    <ContextNode isPulsing={isPulsing} />

                    {agents.map(agent => (
                        <Agent key={agent.id} position={agent.pos} color={agent.color} speed={agent.speed} isPulsing={isPulsing} />
                    ))}

                    <OrbitControls enableZoom={false} autoRotate={!isPulsing} autoRotateSpeed={0.5} />

                    <EffectComposer>
                        <Bloom luminanceThreshold={0.2} luminanceSmoothing={0.9} height={300} intensity={isPulsing ? 2.5 : 1.5} />
                        <Noise opacity={0.05} />
                    </EffectComposer>
                </Canvas>

                {/* Scanline Overlay */}
                <div className="absolute inset-0 pointer-events-none bg-[linear-gradient(rgba(18,16,16,0)_50%,rgba(0,0,0,0.25)_50%),linear-gradient(90deg,rgba(255,0,0,0.06),rgba(0,255,0,0.02),rgba(0,0,255,0.06))] bg-[length:100%_4px,3px_100%] opacity-20"></div>
            </div>

            {/* Stats & Logs - 1/3 width */}
            <div className="flex flex-col gap-6">
                {/* Real-time Logs */}
                <div className="flex-1 bg-[#050505] border border-white/5 rounded-2xl overflow-hidden flex flex-col shadow-inner">
                    <div className="px-5 py-4 border-b border-white/5 bg-white/5 flex justify-between items-center">
                        <div className="flex items-center gap-2 text-xs font-bold text-white/70 tracking-widest uppercase">
                            <Terminal size={14} className="text-blue-500" /> Neural Bus Logs
                        </div>
                        <div className="flex gap-1.5">
                            <div className="w-2 h-2 rounded-full bg-red-500/50"></div>
                            <div className="w-2 h-2 rounded-full bg-yellow-500/50"></div>
                            <div className="w-2 h-2 rounded-full bg-green-500/50"></div>
                        </div>
                    </div>

                    <div className="flex-1 p-5 font-mono text-[10px] space-y-2 overflow-y-auto overflow-x-hidden scrollbar-hide bg-[linear-gradient(to_bottom,transparent,rgba(0,0,0,0.2))]">
                        {isMounted && logs.map((log) => (
                            <div key={log.id} className="flex gap-3 group">
                                <span className="text-white/20 whitespace-nowrap">[{log.time}]</span>
                                <span className={
                                    log.type === 'push' ? 'text-red-400 font-bold' :
                                        log.type === 'event' ? 'text-yellow-400' :
                                            log.type === 'atlas' ? 'text-green-500' : 'text-blue-400/80'
                                }>{log.msg}</span>
                            </div>
                        ))}
                        {isPulsing && (
                            <div className="flex gap-3 animate-pulse">
                                <span className="text-red-500 font-bold tracking-widest text-[8px] uppercase">{">>>"} INTERRUPT SIGNAL PROPAGATING</span>
                            </div>
                        )}
                        <div id="logs-end"></div>
                    </div>
                </div>

                {/* Active Mini Stats */}
                <div className="bg-[#050505] border border-white/5 rounded-2xl p-5 flex flex-col gap-4">
                    <div className="flex items-center gap-2 text-xs font-bold text-white/70 tracking-widest uppercase">
                        <Shield size={14} className="text-purple-500" /> Governance Sync
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                        <div className="p-3 rounded-xl bg-white/5 border border-white/5">
                            <p className="text-[10px] text-white/40 uppercase mb-1">Hallucination Mitigation</p>
                            <p className="text-lg font-black text-green-500">ACTIVE</p>
                        </div>
                        <div className="p-3 rounded-xl bg-white/5 border border-white/5">
                            <p className="text-[10px] text-white/40 uppercase mb-1">Pruning Confidence</p>
                            <p className="text-lg font-black text-blue-400">99.2%</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
