# Copyright 2020 Planet Labs, Inc.
# Copyright 2022 Planet Labs PBC.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not
# use this file except in compliance with the License. You may obtain a copy of
# the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations under
# the License.
"""Example of creating and downloading multiple orders.

This is an example of submitting two orders, waiting for them to complete, and
downloading them. The orders each clip a set of images to a specific area of
interest (AOI), so they cannot be combined into one order.

[Planet Explorer](https://www.planet.com/explorer/) was used to define
the AOIs and get the image ids.
"""
import asyncio
import os

import planet

DOWNLOAD_DIR = os.getenv('TEST_DOWNLOAD_DIR', '.')


def create_requests():
    """Create and return a list of order requests for clipping images to AOIs.
    
    Each request contains:
    - Order name
    - Product specification
    - Clip tool with AOI geometry
    """
    return [
        {
            'name': 'order_1_clipped',
            'products': [
                {
                    'item_ids': ['20221003_161029_38_222a'],
                    'item_type': 'PSScene',
                    'product_bundle': 'analytic_sr'
                }
            ],
            'tools': [
                {
                    'clip': {
                        'aoi': {
                            'type': 'Polygon',
                            'coordinates': [[
                                [-122.37, 37.82],
                                [-122.38, 37.82],
                                [-122.38, 37.83],
                                [-122.37, 37.83],
                                [-122.37, 37.82]
                            ]]
                        }
                    }
                }
            ]
        },
        {
            'name': 'order_2_clipped',
            'products': [
                {
                    'item_ids': ['20221005_161030_38_222b'],
                    'item_type': 'PSScene',
                    'product_bundle': 'analytic_sr'
                }
            ],
            'tools': [
                {
                    'clip': {
                        'aoi': {
                            'type': 'Polygon',
                            'coordinates': [[
                                [-122.40, 37.80],
                                [-122.41, 37.80],
                                [-122.41, 37.81],
                                [-122.40, 37.81],
                                [-122.40, 37.80]
                            ]]
                        }
                    }
                }
            ]
        }
    ]


async def create_and_download(client, order_detail, directory):
    """Make an order, wait for completion, download files as a single task."""
    with planet.reporting.StateBar(state='creating') as reporter:
        order = await client.create_order(order_detail)
        reporter.update(state='created', order_id=order['id'])
        await client.wait(order['id'], callback=reporter.update_state)

    await client.download_order(order['id'], directory, progress_bar=True)


async def main():
    async with planet.Session() as sess:
        client = sess.client('orders')

        requests = create_requests()

        await asyncio.gather(*[
            create_and_download(client, request, DOWNLOAD_DIR)
            for request in requests
        ])


if __name__ == '__main__':
    asyncio.run(main())
