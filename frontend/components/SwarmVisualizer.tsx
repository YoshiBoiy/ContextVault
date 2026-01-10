'use client';

import { Canvas, useFrame } from '@react-three/fiber';
import {
    OrbitControls,
    Sphere,
    MeshDistortMaterial,
    Float,
    MeshWobbleMaterial,
    Stars,
    Line,
    Text
} from '@react-three/drei';
import { Bloom, EffectComposer, Noise } from '@react-three/postprocessing';
import { useState, useRef, useMemo, useEffect } from 'react';
import * as THREE from 'three';
import { Zap, Terminal, Activity, Database, Shield, ShoppingCart, CheckCircle2, ArrowRight } from 'lucide-react';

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

function SynapseNode({ isPulsing, synapse }: { isPulsing: boolean, synapse: any }) {
    // Map status to colors
    const getStatusColor = (status: string) => {
        switch (status?.toUpperCase()) {
            case 'FLAG':
            case 'FLAGGED':
                return '#ffaa00'; // Amber
            case 'PRUNE':
            case 'PRUNED':
                return '#444444'; // Gray
            case 'CLEAR':
            case 'ACTIVE':
            default:
                return '#00f2ff'; // Cyan
        }
    };

    const color = getStatusColor(synapse?.status);

    return (
        <group>
            {/* Outer Glow */}
            <Sphere args={[1.2, 32, 32]}>
                <meshBasicMaterial color={isPulsing ? "#ff0000" : (color)} transparent opacity={0.1} />
            </Sphere>

            {/* Core */}
            <Sphere args={[0.8, 64, 64]}>
                <MeshDistortMaterial
                    color={isPulsing ? "#ff3333" : color}
                    speed={isPulsing ? 5 : 2}
                    distort={isPulsing ? 0.6 : 0.3}
                    radius={1}
                    emissive={isPulsing ? "#ff0000" : color}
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

            {/* Status Indicator Label */}
            {synapse?.name && (
                <Text
                    position={[0, 2.2, 0]}
                    fontSize={0.25}
                    color="white"
                    anchorX="center"
                    anchorY="middle"
                    font="/fonts/Inter-Bold.woff"
                >
                    {synapse.name.toUpperCase()}
                </Text>
            )}

            {synapse?.status && synapse.status !== 'active' && (
                <Text
                    position={[0, 1.8, 0]}
                    fontSize={0.2}
                    color={color}
                    anchorX="center"
                    anchorY="middle"
                >
                    {synapse.status.toUpperCase()}
                </Text>
            )}
        </group>
    );
}

export default function SwarmVisualizer() {
    console.log('--- SwarmVisualizer Loaded (v2) ---');
    const [isPulsing, setIsPulsing] = useState(false);
    const [isMounted, setIsMounted] = useState(false);
    const [activeSynapse, setActiveSynapse] = useState<any>(null);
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

        const connect = () => {
            try {
                const ws = new WebSocket('ws://localhost:8000/ws/swarm');
                ws.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    const now = new Date().toLocaleTimeString('en-US', { hour12: false });

                    // Handle purchase activation
                    if (data.type === 'MODULE_ACTIVATED') {
                        setIsPulsing(true);
                        const synapseData = data.data;
                        setActiveSynapse(synapseData);
                        setLogs(prev => [
                            ...prev.slice(-10),
                            { msg: `X402: PURCHASE VERIFIED [${data.tx_hash.slice(0, 8)}...]`, type: "push", id: Date.now().toString(), time: now },
                            { msg: `SWARM: INJECTING ${synapseData.name}...`, type: "push", id: (Date.now() + 1).toString(), time: now }
                        ]);
                        setTimeout(() => setIsPulsing(false), 3000);
                        return;
                    }

                    // Handle usage heartbeats
                    if (data.type === 'USAGE_HEARTBEAT') {
                        setIsPulsing(true);
                        const synapseData = data.data;
                        setActiveSynapse({ ...synapseData, synapse_id: data.module_id });
                        setLogs(prev => [
                            ...prev.slice(-10),
                            { msg: `USAGE: ${synapseData.name} invoked (${data.execution_time_ms}ms)`, type: "atlas", id: Date.now().toString(), time: now }
                        ]);
                        setTimeout(() => setIsPulsing(false), 1000);
                        return;
                    }

                    // Handle updates (impulses and drift)
                    if (data.type === 'UPDATE' || data.type === 'PIVOT') {
                        setIsPulsing(true);
                        const synapseData = data.data || { synapse_id: data.synapse_id, status: data.action || 'active', name: data.synapse_id };
                        setActiveSynapse(synapseData);
                        setTimeout(() => setIsPulsing(false), 3000);

                        const status = (synapseData.status || synapseData.action)?.toUpperCase();

                        setLogs(prev => [
                            ...prev.slice(-10),
                            { msg: `IMPULSE: ${synapseData.name || synapseData.synapse_id} [${status || 'ACTIVE'}]`, type: "event", id: Date.now().toString(), time: now },
                            { msg: status === 'PRUNE' ? `PRUNING SYNAPSE DATA...` : (data.type === 'PIVOT' ? `JURY PIVOT: ${data.reason.slice(0, 30)}...` : `PUSHING PIVOT TO SWARM...`), type: data.type === 'PIVOT' ? 'push' : 'event', id: (Date.now() + 1).toString(), time: now }
                        ]);
                    }
                };
                ws.onopen = () => console.log('WebSocket Connected');
                ws.onclose = () => setTimeout(connect, 2000);
            } catch (e) {
                setTimeout(connect, 2000);
            }
        };
        connect();
    }, []);

    if (!isMounted) return null;

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 h-[600px] bg-[#020202] rounded-2xl overflow-hidden border border-white/5 relative group">
                <div className="absolute top-6 left-6 z-10 flex flex-col gap-1 pointer-events-none">
                    <div className="flex items-center gap-2 text-[10px] font-bold tracking-[0.2em] text-blue-500/80 uppercase">
                        <Activity size={12} className="animate-pulse" /> Live Neural State
                    </div>
                    <h2 className="text-2xl font-black text-white/90 tracking-tighter uppercase tracking-[-0.05em]">SWARM_VIEWER_01</h2>
                </div>

                <Canvas camera={{ position: [0, 0, 15], fov: 45 }}>
                    <color attach="background" args={['#020202']} />
                    <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
                    <ambientLight intensity={0.2} />
                    <pointLight position={[10, 10, 10]} intensity={1} />

                    <SynapseNode isPulsing={isPulsing} synapse={activeSynapse} />

                    {agents.map(agent => (
                        <Agent key={agent.id} position={agent.pos} color={agent.color} speed={agent.speed} isPulsing={isPulsing} />
                    ))}

                    <OrbitControls enableZoom={false} autoRotate={!isPulsing} autoRotateSpeed={0.5} />

                    <EffectComposer>
                        <Bloom luminanceThreshold={0.2} luminanceSmoothing={0.9} height={300} intensity={isPulsing ? 2.5 : 1.5} />
                        <Noise opacity={0.05} />
                    </EffectComposer>
                </Canvas>

                <div className="absolute inset-x-0 bottom-0 h-32 bg-gradient-to-t from-black to-transparent pointer-events-none"></div>

                {/* Quick Demo Controls */}
                <div className="absolute bottom-6 left-6 z-20 flex flex-col gap-3">
                    <div className="bg-black/60 backdrop-blur-xl border border-white/10 p-5 rounded-3xl space-y-4 shadow-2xl">
                        <p className="text-[9px] font-black text-white/40 uppercase tracking-[0.3em]">Demo Orchestration</p>
                        <div className="grid grid-cols-1 gap-3">
                            <button
                                onClick={async () => {
                                    try {
                                        await fetch('http://localhost:8000/api/synapses/test', { method: 'POST' });
                                    } catch (e) { console.error(e); }
                                }}
                                className="flex items-center justify-between gap-6 px-5 py-3 bg-blue-500/10 border border-blue-500/20 rounded-2xl text-blue-400 hover:bg-blue-500 hover:text-white transition-all group"
                            >
                                <div className="flex items-center gap-3">
                                    <Zap size={16} className="group-hover:animate-pulse" />
                                    <span className="text-[11px] font-black uppercase tracking-widest">Trigger Impulse</span>
                                </div>
                                <ArrowRight size={14} className="opacity-0 group-hover:opacity-100 -translate-x-2 group-hover:translate-x-0 transition-all" />
                            </button>
                            <button
                                onClick={async () => {
                                    try {
                                        await fetch('http://localhost:8000/api/governance/drift-demo', { method: 'POST' });
                                    } catch (e) { console.error(e); }
                                }}
                                className="flex items-center justify-between gap-6 px-5 py-3 bg-purple-500/10 border border-purple-500/20 rounded-2xl text-purple-400 hover:bg-purple-500 hover:text-white transition-all group"
                            >
                                <div className="flex items-center gap-3">
                                    <Shield size={16} className="group-hover:scale-110 transition-transform" />
                                    <span className="text-[11px] font-black uppercase tracking-widest">Force Drift Demo</span>
                                </div>
                                <ArrowRight size={14} className="opacity-0 group-hover:opacity-100 -translate-x-2 group-hover:translate-x-0 transition-all" />
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <div className="flex flex-col gap-6">
                <div className="flex-1 bg-[#050505] border border-white/5 rounded-2xl overflow-hidden flex flex-col shadow-inner">
                    <div className="px-5 py-4 border-b border-white/5 bg-white/5 flex justify-between items-center">
                        <div className="flex items-center gap-2 text-xs font-bold text-white/70 tracking-widest uppercase">
                            <Terminal size={14} className="text-blue-500" /> Neural Bus Logs
                        </div>
                        <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></div>
                    </div>

                    <div className="flex-1 p-5 font-mono text-[10px] space-y-2 overflow-y-auto overflow-x-hidden scrollbar-hide">
                        {logs.map((log) => (
                            <div key={log.id} className="flex gap-3 animate-in slide-in-from-left-2 duration-300">
                                <span className="text-white/20 whitespace-nowrap">[{log.time}]</span>
                                <span className={
                                    log.type === 'push' ? 'text-red-400 font-bold' :
                                        log.type === 'event' ? 'text-yellow-400' :
                                            log.type === 'atlas' ? 'text-green-500' : 'text-blue-400/80'
                                }>{log.msg}</span>
                            </div>
                        ))}
                    </div>
                </div>

                <div className="bg-[#050505] border border-white/5 rounded-2xl p-5 flex flex-col gap-4">
                    <div className="flex items-center gap-2 text-xs font-bold text-white/70 tracking-widest uppercase">
                        <Shield size={14} className="text-purple-500" /> Governance Sync
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                        <div className="p-4 rounded-2xl bg-white/5 border border-white/5 flex flex-col gap-1">
                            <p className="text-[8px] text-white/30 uppercase font-black tracking-widest">Hallucination Mitigation</p>
                            <div className="flex items-center gap-2">
                                <CheckCircle2 size={14} className="text-green-500" />
                                <p className="text-sm font-black text-white">ACTIVE</p>
                            </div>
                        </div>
                        <div className="p-4 rounded-2xl bg-white/5 border border-white/5 flex flex-col gap-1">
                            <p className="text-[8px] text-white/30 uppercase font-black tracking-widest">Jury Confidence</p>
                            <p className="text-sm font-black text-blue-400 tracking-tighter">99.2%</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
