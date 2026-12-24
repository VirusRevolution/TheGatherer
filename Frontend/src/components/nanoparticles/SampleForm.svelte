<script>
    import { formDraft } from '../../lib/formDraft.svelte.js';
    import { post } from '../../lib/api.svelte';
    import { sample_fields } from './fields.svelte';

    let { experimentId, onSave, saving = $bindable(false) } = $props();

	let data = $state({ id: 0, experiment_id: experimentId });
    let error = $state('');

    const draft = formDraft(['nanoparticle-sample', experimentId]);

    async function saveSample(event) {
        event.preventDefault();
        const values = new FormData(event.currentTarget);

        saving = true;
        error = '';
        try {
            const response = await post(`nanoparticle/${experimentId}/samples`, data);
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
    h3{
        grid-column-end: span 2;
    }
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
        row-gap: 3px;
    }
    label{
        display: block;
        text-transform: capitalize;
        text-align: right;
        padding: 0 10px 0;
    }
</style>

<h3>Add sequencing sample</h3>
<form use:draft.attach onsubmit={draft.submit(saveSample)}>
    {#each sample_fields as field}
    <label>{field.replace(/_/g, ' ')}</label>
    <input type="text" bind:value={data[field]} />
    {/each}
    <span></span>
    <button type="submit" disabled={saving}>Save sample</button>
</form>

{#if error}<p role="alert">{error}</p>{/if}

<pre>
	<code>
		{JSON.stringify(data, null, 2)}
	</code>
</pre>