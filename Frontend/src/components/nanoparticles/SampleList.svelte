<script>
    import Form from './SampleForm.svelte';

    import FileForm from '../FileForm.svelte';
    import FileList from '../FileList.svelte';
    import Overlay  from '../Overlay.svelte';

    import { get }          from '../../lib/api.svelte';
	import { sample_fields } from './fields.svelte';


    let { npt, canEdit } = $props();

    let showForm = $state(false);
    let editSample = $state(null);
    let uploadSample = $state(null);

    let samples = $state([]);
    let saving = $state(false);

    async function loadSamples(){
        const resp = await get(`nanoparticle/${npt.experiment_id}/samples`);
        if (resp.ok) samples = await resp.json();
    }

	function overlayClosed() {
        if (!saving) {
            showForm = false;
            editSample = null;
        }
    }

    function sampleSaved(sample) {
        if (editSample) samples = samples.map(entry => entry.id === sample.id ? sample : entry);
        else samples = [...samples, sample];
        showForm = false;
        editSample = null;
    }

    function onUpload(changedSample, complete) {
        const sample = samples.find(sample => sample.id === changedSample.id && sample.experiment_id === changedSample.experiment_id);
        if (sample) sample.files = changedSample.files;
        if (complete && uploadSample === sample) uploadSample = null;
    }

    $effect(loadSamples);
</script>

<style>
    table {
        border-collapse: collapse;
    }
    th, td {
        border: 1px solid #999;
        padding: .5rem 1rem;
        text-align: left;
    }
    th{
        text-transform: capitalize;
    }
</style>

<h2>Samples</h2>
<button onclick={() => showForm = true}>Add sample</button>

<div style="overflow-x: auto">
    <table>
        <thead>
			<tr>
				{#each sample_fields as field}
				<th scope="col">{field.replace('_',' ')}</th>
				{/each}
                <th scope="col">Files</th>
			</tr>
        </thead>
        <tbody>
            {#each samples as sample (sample.id)}
            <tr>
                {#each sample_fields as field}
                <td>{sample[field] ?? '—'}</td>
                {/each}
                <td><button onclick={() => uploadSample = sample}>Add file(s)</button>
                    {#if canEdit}<button onclick={() => editSample = sample}>Edit Sample</button>{/if}
                </td>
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

{#if showForm || editSample}
<Overlay {overlayClosed} fixed={!!editSample}>
    <Form experimentId={npt.experiment_id} sample={editSample} onSave={sampleSaved} bind:saving />
</Overlay>
{/if}

{#if uploadSample}
<Overlay overlayClosed={() => uploadSample = null}>
    <FileForm caption="Add file to sample {uploadSample.id}" target="nanoparticle/{encodeURIComponent(uploadSample.experiment_id)}/samples/{encodeURIComponent(uploadSample.id)}/files" {onUpload} />
</Overlay>
{/if}

<!--
<pre>
    <code>
{JSON.stringify(npt, null, 2)}
    </code>
</pre>
<!-- -->