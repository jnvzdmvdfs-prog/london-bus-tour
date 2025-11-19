/**
 * AudioPlayer - Manages audio playback and queue
 */
class AudioPlayer {
    constructor() {
        this.audio = new Audio();
        this.queue = [];
        this.currentTrack = null;
        this.isPlaying = false;
        this.volume = 0.8;

        this.audio.volume = this.volume;

        // Event listeners
        this.audio.addEventListener('ended', () => this.onTrackEnded());
        this.audio.addEventListener('timeupdate', () => this.onTimeUpdate());
        this.audio.addEventListener('error', (e) => this.onError(e));

        // Callbacks
        this.onPlayStateChange = null;
        this.onProgress = null;
        this.onQueueChange = null;
        this.onTrackChange = null;
    }

    /**
     * Add track to queue
     */
    addToQueue(track) {
        this.queue.push(track);
        this.onQueueChange?.(this.queue);

        // If nothing is playing, start playback
        if (!this.isPlaying && !this.currentTrack) {
            this.playNext();
        }
    }

    /**
     * Play next track in queue
     */
    playNext() {
        if (this.queue.length === 0) {
            this.currentTrack = null;
            this.isPlaying = false;
            this.onPlayStateChange?.(false);
            this.onTrackChange?.(null);
            return;
        }

        this.currentTrack = this.queue.shift();
        this.onQueueChange?.(this.queue);
        this.onTrackChange?.(this.currentTrack);

        // Load and play audio
        this.audio.src = this.currentTrack.audio_url;
        this.audio.load();
        this.play();
    }

    /**
     * Play/resume audio
     */
    play() {
        this.audio.play()
            .then(() => {
                this.isPlaying = true;
                this.onPlayStateChange?.(true);
            })
            .catch(err => {
                console.error('Playback failed:', err);
                this.onError(err);
            });
    }

    /**
     * Pause audio
     */
    pause() {
        this.audio.pause();
        this.isPlaying = false;
        this.onPlayStateChange?.(false);
    }

    /**
     * Toggle play/pause
     */
    togglePlayPause() {
        if (this.isPlaying) {
            this.pause();
        } else {
            this.play();
        }
    }

    /**
     * Skip current track
     */
    skip() {
        this.playNext();
    }

    /**
     * Replay current track
     */
    replay() {
        if (this.currentTrack) {
            this.audio.currentTime = 0;
            this.play();
        }
    }

    /**
     * Set volume (0-1)
     */
    setVolume(volume) {
        this.volume = Math.max(0, Math.min(1, volume));
        this.audio.volume = this.volume;
    }

    /**
     * Clear queue
     */
    clearQueue() {
        this.queue = [];
        this.onQueueChange?.(this.queue);
    }

    /**
     * Stop playback and clear queue
     */
    stop() {
        this.pause();
        this.audio.currentTime = 0;
        this.clearQueue();
        this.currentTrack = null;
        this.onTrackChange?.(null);
    }

    /**
     * Handle track ended
     */
    onTrackEnded() {
        this.playNext();
    }

    /**
     * Handle time update for progress bar
     */
    onTimeUpdate() {
        if (this.audio.duration) {
            const progress = (this.audio.currentTime / this.audio.duration) * 100;
            this.onProgress?.(progress);
        }
    }

    /**
     * Handle playback errors
     */
    onError(error) {
        console.error('Audio error:', error);
        this.isPlaying = false;
        this.onPlayStateChange?.(false);

        // Try to play next track
        setTimeout(() => this.playNext(), 1000);
    }

    /**
     * Get current playback state
     */
    getState() {
        return {
            isPlaying: this.isPlaying,
            currentTrack: this.currentTrack,
            queueLength: this.queue.length,
            currentTime: this.audio.currentTime,
            duration: this.audio.duration,
            volume: this.volume
        };
    }
}
