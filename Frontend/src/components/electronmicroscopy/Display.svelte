<script>
    import Form from './Form.svelte';
    import SampleList from './SampleList.svelte';
    import Overlay from '../Overlay.svelte';

    let { em } = $props();

    let preparation = $state(null);
    let imaging = $state(null);
    let missingMode = $state(null);

    function sync() {
        preparation = em?.preparation ?? null;
        imaging = em?.imaging ?? null;
        missingMode = null;
    }

    function onSave(saved) {
        if (saved.preparation) preparation = saved.preparation;
        if (saved.imaging) imaging = saved.imaging;
        missingMode = null;
    }

    $effect(sync);
</script>

<style>
    tbody th {
        text-align: right;
    }
    td {
        text-align: left;
        padding-right: 20px;
    }
    table {
        border-spacing: 10px 0;
    }
</style>

<section class="sequencing">
    <h1>Electron Microscopy</h1>

    <table>
        <thead>
            <tr>
                <th colspan="2">Sample Preparation</th>
                <th colspan="2">Imaging Modalities</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <th>Details</th>
                <td>{preparation?.sample_preparation_details?.length ? preparation.sample_preparation_details.join(', ') : '—'}</td>
                <th>Instrument</th>
                <td>{imaging?.instrument ?? '—'}</td>
            </tr>
            <tr>
                <th>Additional details</th>
                <td>{preparation?.sample_prep_additional_details ?? '—'}</td>
                <th>Modality notes</th>
                <td>{imaging?.imaging_modality_notes?.length ? imaging.imaging_modality_notes.join(', ') : '—'}</td>
            </tr>
            <tr>
                <th>Notes</th>
                <td>{preparation?.notes ?? '—'}</td>
                <th>Sample quality remarks</th>
                <td>{imaging?.sample_quality_remarks ?? '—'}</td>
            </tr>
            <tr>
                <td colspan="2">
                    {#if !preparation}
                    <button onclick={() => missingMode = 'preparation'}>Add Sample Preparation</button>
                    {/if}
                </td>
                <th>Notes</th>
                <td>{imaging?.notes ?? '—'}</td>
            </tr>
            {#if !imaging}
            <tr>
                <td colspan="2"></td>
                <td colspan="2">
                    <button onclick={() => missingMode = 'imaging'}>Add Imaging Modalities</button>
                </td>
            </tr>
            {/if}
        </tbody>
    </table>

    <SampleList experimentId={em.experiment_id} />
</section>

{#if missingMode}
<Overlay overlayClosed={() => missingMode = null}>
    <Form experiment={{ id: em.experiment_id, title: em.experiment_id, description: '' }} mode={missingMode} {onSave} />
</Overlay>
{/if}

