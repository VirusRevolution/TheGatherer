<script>
    import { user } from '../../lib/user.svelte';
    import BatchForm from './BatchForm.svelte';
    import Overlay from '../Overlay.svelte';
    import { get } from '../../lib/api.svelte';

    let { batch } = $props();
    let detail = $state(null);
    let editing = $state(false);

    function onSave(updated){
        detail = updated;
        editing = false;
    }

    async function loadBatchDetails(){
        if (batch){
            const resp = await get(`infection/batch/${encodeURIComponent(batch.id)}`);
            detail = resp.ok ? await resp.json() : null;
        }
    }

    $effect(loadBatchDetails);
</script>

{#if detail}
<div class="detail-heading">
    <h2>Infection Details</h2>
    {#if user.is_admin || batch.responsible_person === user.id}
    <button onclick={() => editing = true}>Edit Infection Details</button>
    {/if}
</div>
<table>
    <tbody>
        <tr>
            <th>Batch Number</th>
            <td>{detail.batch_number}</td>
        </tr>
        <tr>
            <th>Preparation Date</th>
            <td>{detail.batch_prep_date}</td>
        </tr>
        <tr>
            <th>Cell Culture Passage</th>
            <td>{detail.cell_culture_passage}</td>
        </tr>
        <tr>
            <th>Material Type</th>
            <td>{detail.material_type}</td>
        </tr>
        <tr>
            <th>Material Volume</th>
            <td>{detail.material_volume}&nbsp;mL</td>
        </tr>
        <tr>
            <th>Physical state</th>
            <td>{detail.physical_state}</td>
        </tr>
        <tr>
            <th>Reconstitution Method</th>
            <td>{detail.reconstitution_method}</td>
        </tr>
        <tr>
            <th>Culture Medium</th>
            <td>{detail.culture_medium}</td>
        </tr>
        <tr>
            <th>Antibiotics</th>
            <td>{detail.antibiotics}</td>
        </tr>
        <tr>
            <th>Titer</th>
            <td>{detail.titer}&nbsp;TCID<sub>50</sub>/mL</td>
        </tr>
        <tr>
            <th>Storage Specification</th>
            <td>{detail.storage_spec}</td>
        </tr>
        <tr>
            <th>Contamination</th>
            <td>{detail.contamination}</td>
        </tr>
        <tr>
            <th>Treatment</th>
            <td>{detail.treatment}</td>
        </tr>
        <tr>
            <th>Identity Method(s)</th>
            <td>{detail.identity_methods}</td>
        </tr>
        {#if detail.notes}
        <tr>
            <th scope="row">Notes</th>
            <td>{detail.notes}</td>
        </tr>
        {/if}
    </tbody>
</table>
{#if editing}
<Overlay overlayClosed={() => editing = false} fixed>
    <BatchForm batch_id={batch.id} details={detail} {onSave} />
</Overlay>
{/if}
{/if}

<style>
    .detail-heading {
        text-align: center;
    }
</style>
