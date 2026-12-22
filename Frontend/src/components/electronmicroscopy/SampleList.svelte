<script>
    import Form from './SampleForm.svelte';
    import { sample_fields } from './fields.svelte';

    import FileForm from '../FileForm.svelte';
    import FileList from '../FileList.svelte';
    import Overlay  from '../Overlay.svelte';

    import { get } from '../../lib/api.svelte';

    let { experimentId } = $props();

    let showForm = $state(false);
    let uploadSample = $state(null);

    let samples = $state([]);
    let saving = $state(false);

    async function loadSamples() {
        samples = [];
        const resp = await get(`electronmicroscopy/${encodeURIComponent(experimentId)}/samples`);
        if (resp.ok) samples = await resp.json();
    }

    function overlayClosed() {
        if (!saving) showForm = false;
    }

    function sampleSaved(sample) {
        samples = [...samples, sample];
        showForm = false;
    }

    function onUpload(changedSample, complete) {
        const sample = samples.find(sample => sample.id === changedSample.id && sample.experiment_id === changedSample.experiment_id);
        if (sample) sample.files = changedSample.files;
        if (complete && uploadSample === sample) uploadSample = null;
    }

    $effect(loadSamples);
</script>

<h2>Samples</h2>
<button onclick={() => showForm = true}>Add sample</button>

<div style="overflow-x: auto">
    <table>
        <thead>
            <tr>
                {#each sample_fields as [key, label] (key)}
                <th scope="col">{label}</th>
                {/each}
                <th scope="col">Files</th>
            </tr>
        </thead>
        <tbody>
            {#each samples as sample (sample.id)}
            <tr>
                {#each sample_fields as [key] (key)}
                <td>{sample[key] ?? '—'}</td>
                {/each}
                <td><button onclick={() => uploadSample = sample}>Add file(s)</button></td>
            </tr>
            {#if sample.files.length}
            <tr>
                <td colspan={sample_fields.length + 1}><FileList file_ids={sample.files} /></td>
            </tr>
            {/if}
            {/each}
        </tbody>
    </table>
</div>

{#if showForm}
<Overlay {overlayClosed}>
    <Form {experimentId} onSave={sampleSaved} bind:saving />
</Overlay>
{/if}

{#if uploadSample}
<Overlay overlayClosed={() => uploadSample = null}>
    <FileForm
        caption="Add file to sample {uploadSample.id}"
        target="electronmicroscopy/{encodeURIComponent(uploadSample.experiment_id)}/samples/{encodeURIComponent(uploadSample.id)}/files"
        {onUpload}
    />
</Overlay>
{/if}

