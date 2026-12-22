<script>
    import { post } from '../../lib/api.svelte';
    import {
        imaging_modality_options,
        instrument_options,
        sample_preparation_details_options,
    } from './fields.svelte';

    let { experiment, onSave, mode = 'both' } = $props();

    let prepDetails = $state([]);
    let prepAdditionalDetails = $state('');
    let prepNotes = $state('');

    let instrument = $state(instrument_options[0]);
    let imagingModalities = $state([]);
    let sampleQualityRemarks = $state('');
    let imagingNotes = $state('');

    let savedPreparation = $state(null);
    let savedImaging = $state(null);
    let error = $state('');
    let saving = $state(false);

    async function readError(resp, fallback) {
        try {
            const body = await resp.json();
            return typeof body?.detail === 'string' ? body.detail : fallback;
        } catch {
            return fallback;
        }
    }

    async function onsubmit(ev) {
        ev.preventDefault();
        if (saving) return;
        saving = true;
        error = '';

        try {
            let preparation = savedPreparation;
            if ((mode === 'both' || mode === 'preparation') && !preparation) {
                const payload = {
                    experiment_id: experiment.id,
                    sample_preparation_details: prepDetails,
                    sample_prep_additional_details: prepAdditionalDetails.trim() || null,
                    notes: prepNotes.trim() || null,
                };
                const resp = await post('electronmicroscopy/preparation', payload);
                if (!resp.ok) {
                    error = await readError(resp, 'Could not save sample preparation.');
                    return;
                }
                preparation = await resp.json();
                savedPreparation = preparation;
            }

            let imaging = savedImaging;
            if ((mode === 'both' || mode === 'imaging') && !imaging) {
                const payload = {
                    experiment_id: experiment.id,
                    instrument,
                    imaging_modality_notes: imagingModalities,
                    sample_quality_remarks: sampleQualityRemarks.trim() || null,
                    notes: imagingNotes.trim() || null,
                };
                const resp = await post('electronmicroscopy/imaging', payload);
                if (!resp.ok) {
                    error = await readError(resp, 'Could not save imaging modalities.');
                    return;
                }
                imaging = await resp.json();
                savedImaging = imaging;
            }

            onSave({
                experiment_id: experiment.id,
                preparation,
                imaging,
            });
        } catch {
            error = 'Could not save electron microscopy record.';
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
        width: min(40rem, 85vw);
    }
    label {
        display: block;
        text-align: right;
        padding: 0 10px 0;
    }
    .checkbox-group {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: 0.25rem;
    }
    .checkbox-group label {
        text-align: left;
        padding: 0;
    }
</style>

<h2>Add Electron Microscopy Data</h2>
<p>{experiment.id}: {experiment.title}</p>
<p>{experiment.description}</p>

<form {onsubmit}>
    {#if mode === 'both' || mode === 'preparation'}
    <h3>Sample Preparation</h3>
    <label>Sample preparation details</label>
    <div class="checkbox-group">
        {#each sample_preparation_details_options as option (option)}
        <label>
            <input type="checkbox" value={option} bind:group={prepDetails} disabled={saving || Boolean(savedPreparation)} />
            {option}
        </label>
        {/each}
    </div>

    <label for="em-prep-additional">Sample prep additional details</label>
    <textarea id="em-prep-additional" bind:value={prepAdditionalDetails} disabled={saving || Boolean(savedPreparation)}></textarea>

    <label for="em-prep-notes">Additional notes</label>
    <textarea id="em-prep-notes" bind:value={prepNotes} disabled={saving || Boolean(savedPreparation)}></textarea>
    {/if}

    {#if mode === 'both' || mode === 'imaging'}
    <h3>Imaging Modalities</h3>
    <label for="em-instrument">Instrument</label>
    <select id="em-instrument" bind:value={instrument} required disabled={saving || Boolean(savedImaging)}>
        {#each instrument_options as option (option)}
        <option value={option}>{option}</option>
        {/each}
    </select>

    <label>Imaging modality notes</label>
    <div class="checkbox-group">
        {#each imaging_modality_options as option (option)}
        <label>
            <input type="checkbox" value={option} bind:group={imagingModalities} disabled={saving || Boolean(savedImaging)} />
            {option}
        </label>
        {/each}
    </div>

    <label for="em-quality-remarks">Remarks for sample quality, purity, difficulty</label>
    <textarea id="em-quality-remarks" bind:value={sampleQualityRemarks} disabled={saving || Boolean(savedImaging)}></textarea>

    <label for="em-imaging-notes">Additional notes</label>
    <textarea id="em-imaging-notes" bind:value={imagingNotes} disabled={saving || Boolean(savedImaging)}></textarea>
    {/if}

    <span></span>
    <button type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save electron microscopy record'}</button>
</form>

{#if error}
<p role="alert">{error}</p>
{/if}

