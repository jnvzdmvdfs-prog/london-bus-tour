/**
 * London Bus Tour - Main Application
 */

// Configuration
const API_BASE_URL = window.location.origin;
const UPDATE_INTERVAL = 5000; // Check for new POIs every 5 seconds
const TRIGGER_TIME = 20; // Start audio 20 seconds before POI

// Initialize services
const locationService = new LocationService();
const audioPlayer = new AudioPlayer();

// Application state
const state = {
    currentRoute: null,
    currentDirection: null,
    currentLocation: null,
    upcomingPOIs: [],
    triggeredPOIs: new Set(),
    isActive: false,
    lastUpdate: 0,
    demoMode: false,
    demoPosition: {
        lat: 51.5007,  // Westminster, near Big Ben
        lon: -0.1246,
        accuracy: 10
    },
    demoMovementIndex: 0
};

// DOM elements
const elements = {
    status: document.getElementById('status-text'),
    statusIcon: document.querySelector('.status-icon'),
    routeInfo: document.getElementById('route-info'),
    routeNumber: document.getElementById('route-number'),
    routeDirection: document.getElementById('route-direction'),
    currentPOI: document.getElementById('current-poi'),
    poiName: document.getElementById('poi-name'),
    poiEta: document.getElementById('poi-eta'),
    audioControls: document.getElementById('audio-controls'),
    playPauseBtn: document.getElementById('play-pause-btn'),
    skipBtn: document.getElementById('skip-btn'),
    replayBtn: document.getElementById('replay-btn'),
    progressFill: document.getElementById('progress-fill'),
    queueInfo: document.getElementById('queue-info'),
    queueCount: document.getElementById('queue-count'),
    settingsBtn: document.getElementById('settings-btn'),
    settingsPanel: document.getElementById('settings-panel'),
    closeSettings: document.getElementById('close-settings'),
    voiceSelect: document.getElementById('voice-select'),
    volumeSlider: document.getElementById('volume-slider'),
    demoMode: document.getElementById('demo-mode')
};

/**
 * Initialize the application
 */
function init() {
    console.log('Initializing London Bus Tour...');

    // Set up audio player callbacks
    audioPlayer.onPlayStateChange = handlePlayStateChange;
    audioPlayer.onProgress = handleProgress;
    audioPlayer.onQueueChange = handleQueueChange;
    audioPlayer.onTrackChange = handleTrackChange;

    // Set up event listeners
    elements.playPauseBtn.addEventListener('click', () => audioPlayer.togglePlayPause());
    elements.skipBtn.addEventListener('click', () => audioPlayer.skip());
    elements.replayBtn.addEventListener('click', () => audioPlayer.replay());
    elements.settingsBtn.addEventListener('click', () => toggleSettings());
    elements.closeSettings.addEventListener('click', () => toggleSettings());
    elements.volumeSlider.addEventListener('input', (e) => {
        audioPlayer.setVolume(e.target.value / 100);
    });
    elements.demoMode.addEventListener('change', (e) => {
        state.demoMode = e.target.checked;
        if (state.demoMode) {
            updateStatus('Demo Mode: Simulating location in London...', '🎭');
            startDemoMode();
        } else {
            stopDemoMode();
            updateStatus('Requesting location access...', '📍');
            locationService.startTracking(
                (position) => handleLocationUpdate(position),
                (error) => handleLocationError(error)
            );
        }
    });

    // Start location tracking
    updateStatus('Requesting location access...', '📍');
    locationService.startTracking(
        (position) => handleLocationUpdate(position),
        (error) => handleLocationError(error)
    );
}

/**
 * Handle location update
 */
async function handleLocationUpdate(position) {
    state.currentLocation = position;

    if (!state.isActive) {
        state.isActive = true;
        updateStatus('Detecting bus route...', '🔍');
        await detectBusRoute();
    }

    // Update POIs periodically
    const now = Date.now();
    if (now - state.lastUpdate > UPDATE_INTERVAL) {
        state.lastUpdate = now;
        await updateUpcomingPOIs();
    }

    // Check if we should trigger any POIs
    checkPOITriggers();
}

/**
 * Handle location error
 */
function handleLocationError(error) {
    updateStatus(error, '⚠️');
}

/**
 * Detect which bus route the user is on
 */
async function detectBusRoute() {
    if (!state.currentLocation) return;

    try {
        const response = await fetch(`${API_BASE_URL}/api/detect-bus`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                lat: state.currentLocation.lat,
                lon: state.currentLocation.lon
            })
        });

        const data = await response.json();

        if (data.route) {
            state.currentRoute = data.route;
            state.currentDirection = data.direction;

            elements.routeNumber.textContent = data.route;
            elements.routeDirection.textContent = `→ ${data.direction}`;
            elements.routeInfo.classList.remove('hidden');

            updateStatus('Tour active - Look out the window!', '🎧');

            // Start fetching POIs
            await updateUpcomingPOIs();
        } else {
            updateStatus('No bus detected nearby. Keep moving...', '🚌');
            // Retry in 10 seconds
            setTimeout(() => detectBusRoute(), 10000);
        }
    } catch (error) {
        console.error('Error detecting bus:', error);
        updateStatus('Connection error. Retrying...', '⚠️');
        setTimeout(() => detectBusRoute(), 10000);
    }
}

/**
 * Update upcoming POIs based on current location
 */
async function updateUpcomingPOIs() {
    if (!state.currentLocation || !state.currentRoute) return;

    try {
        const response = await fetch(`${API_BASE_URL}/api/upcoming-pois`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                lat: state.currentLocation.lat,
                lon: state.currentLocation.lon,
                route: state.currentRoute,
                direction: state.currentDirection
            })
        });

        const pois = await response.json();
        state.upcomingPOIs = pois;

    } catch (error) {
        console.error('Error fetching POIs:', error);
    }
}

/**
 * Check if any POIs should trigger audio
 */
function checkPOITriggers() {
    if (!state.upcomingPOIs.length) return;

    for (const poi of state.upcomingPOIs) {
        // Skip if already triggered
        if (state.triggeredPOIs.has(poi.id)) continue;

        // Check if ETA is within trigger window
        if (poi.eta_seconds <= TRIGGER_TIME && poi.eta_seconds > 0) {
            triggerPOI(poi);
            state.triggeredPOIs.add(poi.id);
        }
    }

    // Clean up old triggered POIs (passed more than 1 minute ago)
    state.upcomingPOIs = state.upcomingPOIs.filter(poi => poi.eta_seconds > -60);
}

/**
 * Trigger audio for a POI
 */
async function triggerPOI(poi) {
    console.log('Triggering POI:', poi.name);

    // Show POI info
    elements.poiName.textContent = poi.name;
    elements.poiEta.textContent = `${Math.round(poi.eta_seconds)} seconds away`;
    elements.currentPOI.classList.remove('hidden');

    try {
        // Generate narrative
        const narrativeResponse = await fetch(`${API_BASE_URL}/api/generate-narrative`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                poi_id: poi.id,
                poi_name: poi.name,
                poi_type: poi.type,
                direction: poi.direction || 'ahead'
            })
        });

        const narrative = await narrativeResponse.json();

        // Generate audio
        const audioResponse = await fetch(`${API_BASE_URL}/api/generate-audio`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: narrative.narrative
            })
        });

        const audioData = await audioResponse.json();

        // Add to playback queue
        audioPlayer.addToQueue({
            poi_id: poi.id,
            poi_name: poi.name,
            audio_url: API_BASE_URL + audioData.audio_url,
            narrative: narrative.narrative
        });

        // Show audio controls
        elements.audioControls.classList.remove('hidden');

    } catch (error) {
        console.error('Error triggering POI:', error);
    }
}

/**
 * Handle play state change
 */
function handlePlayStateChange(isPlaying) {
    const icon = elements.playPauseBtn.querySelector('.icon');
    icon.textContent = isPlaying ? '⏸️' : '▶️';
}

/**
 * Handle progress update
 */
function handleProgress(progress) {
    elements.progressFill.style.width = `${progress}%`;
}

/**
 * Handle queue change
 */
function handleQueueChange(queue) {
    if (queue.length > 0) {
        elements.queueCount.textContent = queue.length;
        elements.queueInfo.classList.remove('hidden');
    } else {
        elements.queueInfo.classList.add('hidden');
    }
}

/**
 * Handle track change
 */
function handleTrackChange(track) {
    if (track) {
        elements.poiName.textContent = track.poi_name;
        elements.poiEta.textContent = 'Playing now';
    } else {
        // Hide POI card when no track playing
        setTimeout(() => {
            if (!audioPlayer.currentTrack) {
                elements.currentPOI.classList.add('hidden');
            }
        }, 3000);
    }
}

/**
 * Update status display
 */
function updateStatus(message, icon = '📍') {
    elements.status.textContent = message;
    elements.statusIcon.textContent = icon;
}

/**
 * Toggle settings panel
 */
function toggleSettings() {
    elements.settingsPanel.classList.toggle('hidden');
}

/**
 * Start demo mode with simulated London location
 */
let demoInterval = null;
function startDemoMode() {
    // Stop real GPS tracking
    locationService.stopTracking();

    // Reset state
    state.isActive = false;
    state.currentRoute = '11';  // Famous Route 11 through Westminster
    state.currentDirection = 'Liverpool Street';

    // Show route info
    elements.routeNumber.textContent = state.currentRoute;
    elements.routeDirection.textContent = `→ ${state.currentDirection}`;
    elements.routeInfo.classList.remove('hidden');

    // Simulate movement every 5 seconds
    demoInterval = setInterval(() => {
        // Simulate slight movement (very slow bus in traffic)
        state.demoPosition.lat += 0.0001;  // ~11 meters north
        state.demoPosition.lon += 0.00005; // ~5 meters east

        // Trigger location update with demo position
        handleLocationUpdate({
            lat: state.demoPosition.lat,
            lon: state.demoPosition.lon,
            accuracy: 10,
            timestamp: Date.now()
        });
    }, 5000);

    // Trigger initial update
    handleLocationUpdate({
        lat: state.demoPosition.lat,
        lon: state.demoPosition.lon,
        accuracy: 10,
        timestamp: Date.now()
    });

    updateStatus('Demo Mode: Route 11 through Westminster', '🎭');
}

/**
 * Stop demo mode and return to normal GPS
 */
function stopDemoMode() {
    if (demoInterval) {
        clearInterval(demoInterval);
        demoInterval = null;
    }

    // Reset demo position
    state.demoPosition.lat = 51.5007;
    state.demoPosition.lon = -0.1246;
    state.isActive = false;

    // Clear route info
    elements.routeInfo.classList.add('hidden');
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
