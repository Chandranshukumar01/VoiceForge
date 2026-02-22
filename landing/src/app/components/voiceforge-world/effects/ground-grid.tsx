'use client';

export function GroundGrid() {
  return (
    <>
      {/* Ground plane with glow */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.5, 0]}>
        <planeGeometry args={[100, 100]} />
        <meshStandardMaterial 
          color="#0f172a"
          emissive="#1e293b"
          emissiveIntensity={0.2}
        />
      </mesh>
      
      {/* Grid helper */}
      <gridHelper 
        args={[100, 50, '#3b82f6', '#1e293b']} 
        position={[0, -0.4, 0]} 
      />
    </>
  );
}
