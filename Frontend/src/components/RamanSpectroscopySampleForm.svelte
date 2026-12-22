<script module>
    export const fields = [
        ['id', 'Sample name', true],
        ['notes', 'Notes'],
    ];
</script>

<script>
    import { post } from '../lib/api.svelte';

    let { experimentId, onSave, saving = $bindable(false) } = $props();
    let error = $state('');

    async function saveSample(event) {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        const sample = { experiment: experimentId, files: [] };
        for (const [key] of fields) {
            const value = values.get(key).trim();
            if (value) sample[key] = value;
        }

        saving = true;
        error = '';
        try {
            const response = await post('raman-spectroscopy/samples', sample);
            if (!response.ok) {
                const { detail } = await response.json();
                error = typeof detail === 'string' ? detail : 'Check the sample fields.';
                return;
            }
            onSave(await response.json());
        } catch {
            error = 'Could not save sample.';
        } finally {
            saving = false;
        }
    }
</script>

<style>
    form {
        display: grid;
        gap: 0.75rem;
        width: min(36rem, 85vw);
        max-height: 70vh;
        overflow: auto;
        grid-template-columns: 1fr 1fr;
    }
    input {
        display: block;
        width: 100%;
        box-sizing: border-box;
    }
</style>

<h2>Add Raman spectroscopy sample</h2>
<form onsubmit={saveSample}>
    {#each fields as [key, label, required] (key)}
        <label>
            {label}
            <input name={key} type="text" {required} />
        </label>
    {/each}
    <span></span>
    <button type="submit" disabled={saving}>Save sample</button>
    {#if error}<p role="alert">{error}</p>{/if}
</form>