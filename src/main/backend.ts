import { spawn } from 'node:child_process'
import { join } from 'node:path'
import { app } from 'electron'
import { setTimeout as sleep } from 'node:timers/promises'


const getAppPath = (): string => {
    const exePath = join(app.getAppPath(), 'backend', '.venv', 'Scripts', 'verso.exe')
    console.log(`Backend executable path: ${exePath}`)
    return exePath
}

export function startBackend() {
    const child = spawn(getAppPath(), ['--port', '8000'])
    child.stdout.on('data', (data) => console.log(`[backend] ${data}`))
    child.stderr.on('data', (data) => console.error(`[backend] ${data}`))
    child.on('error', (err) => console.error('[backend] failed to start:', err))
    child.on('exit', (code) => console.log(`[backend] exited with code ${code}`))
    return child
}



export async function waitForHealth(): Promise<boolean> {
    const deadline = Date.now() + 10000 // 10 seconds
    while (Date.now() < deadline) {
        try {
            const response = await fetch('http://localhost:8000/health')
            if (response.ok) {
                return true
            }

        }
        catch(ex) {
            console.log(ex)

        }
        await sleep(200)

    }
    return false
}