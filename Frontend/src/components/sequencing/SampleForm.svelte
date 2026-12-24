<script module>
    export const fields = [
        ['id', 'Sample name', null, true],
        ['number', 'Internal number', 1, true],
        ['run_id', 'Run ID', 1, true],
        ['host_species', 'Host species'],
        ['virus_species', 'Virus species'],
        ['virus_strain', 'Virus strain'],
        ['treatment_genotype', 'Treatment / genotype'],
        ['host_tissue_cell_type', 'Host tissue / cell type'],
        ['moi', 'MOI', 'any'],
        ['age', 'Age / timepoint (s)', 'any'],
        ['material_type', 'Material type', null, true],
        ['concentration_ng_per_ul', 'Concentration (ng/µl)', 'any', true],
        ['total_volume_ul', 'Total volume (µl)', 'any', true],
        ['ratio_260_280', '260/280', 'any'],
        ['ratio_260_230', '260/230', 'any'],
        ['notes', 'Notes'],
    ];
</script>

<script>
    import { formDraft } from '../../lib/formDraft.svelte.js';
    import { post, put } from '../../lib/api.svelte';

    let { experimentId, sample: existing = null, onSave, saving = $bindable(false) } = $props();
    let error = $state('');

    const draft = formDraft(existing ? ['edit-sequencing-sample', experimentId, existing.id] : ['sequencing-sample', experimentId]);

    async function saveSample(event) {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        const sample = { experiment_id: experimentId, files: [] };
        for (const [key, , step] of fields) {
            const value = values.get(key).trim();
            if (value) sample[key] = step ? Number(value) : value;
        }

        saving = true;
        error = '';
        try {
            const endpoint = `sequencing/${encodeURIComponent(experimentId)}/samples`;
            const response = existing ? await put(`${endpoint}/${encodeURIComponent(existing.id)}`, sample) : await post(endpoint, sample);
            if (!response.ok) {
                const { detail } = await response.json();
                error = typeof detail === 'string' ? detail : 'Check the sample fields.';
                return;
            }
            const savedSample = await response.json();
            await draft.clear();
            onSave(savedSample);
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

<h2>{existing ? 'Edit sequencing sample' : 'Add sequencing sample'}</h2>
<form use:draft.attach onsubmit={draft.submit(saveSample)}>
    {#each fields as [key, label, step, required] (key)}
        <label>
            {label}
            <input name={key} type={step ? 'number' : 'text'} {step} value={existing?.[key] ?? ''} readonly={!!existing && key === 'id'} required={required && !existing} min={key === 'age' ? 0 : undefined} />
        </label>
    {/each}
    <span></span>
    <button type="submit" disabled={saving}>Save sample</button>
    {#if error}<p role="alert">{error}</p>{/if}
</form>

