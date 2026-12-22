<script>
    import { post } from '../../lib/api.svelte';
    import { project_group_options } from './fields.svelte';

    let { experimentId, onSave, saving = $bindable(false) } = $props();

    let id = $state('');
    let sample_provider_name = $state('');
    let sample_provider_email = $state('');
    let sample_provider_project = $state('');
    let notes = $state('');
    let error = $state('');

    async function saveSample(event) {
        event.preventDefault();
        if (!id.trim()) {
            error = 'Enter a sample ID.';
            return;
        }

        const sample = {
            id: id.trim(),
            experiment_id: experimentId,
            sample_provider_name: sample_provider_name.trim() || null,
            sample_provider_email: sample_provider_email.trim() || null,
            sample_provider_project: sample_provider_project || null,
            notes: notes.trim() || null,
            files: [],
        };

        saving = true;
        error = '';
        try {
            const response = await post(`electronmicroscopy/${encodeURIComponent(experimentId)}/samples`, sample);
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
    h3 {
        grid-column-end: span 2;
    }
    form {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.5rem;
        width: min(36rem, 85vw);
    }
    label {
        display: block;
        text-align: right;
        padding: 0 10px 0;
    }
</style>

<h3>Add electron microscopy sample</h3>
<form onsubmit={saveSample}>
    <label for="em-sample-id">Sample ID</label>
    <input id="em-sample-id" type="text" bind:value={id} required disabled={saving} />

    <label for="em-provider-name">Sample provider name</label>
    <input id="em-provider-name" type="text" bind:value={sample_provider_name} disabled={saving} />

    <label for="em-provider-email">Sample provider email</label>
    <input id="em-provider-email" type="email" bind:value={sample_provider_email} disabled={saving} />

    <label for="em-provider-project">Sample provider project</label>
    <select id="em-provider-project" bind:value={sample_provider_project} disabled={saving}>
        <option value="">—</option>
        {#each project_group_options as group (group)}
        <option value={group}>{group}</option>
        {/each}
    </select>

    <label for="em-sample-notes">Additional notes</label>
    <textarea id="em-sample-notes" bind:value={notes} disabled={saving}></textarea>

    <span></span>
    <button type="submit" disabled={saving}>Save sample</button>
</form>

{#if error}<p role="alert">{error}</p>{/if}

